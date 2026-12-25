"""03_gateway 负载均衡 demo 内部模块：四个演示场景（轮询、busy 跳过、角色路由、计数 / 不计数）。"""

import time
from collections import Counter

from lb_common import http_json, run_concurrent
from lb_components import BackendNode, MiniBep


def demo_round_robin(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ① 轮询负载均衡：6 个顺序核心回测请求（capacity=5，delay=0.02s） =====")
    bep.capacity = 5
    url = bep.url + "/api/quant/backtest/condition_choose_stock"
    served = [http_json("POST", url, {"seq": i})[1].get("served_by") for i in range(1, 7)]
    print(f"  served_by 序列：{served}；分布：{dict(Counter(served))}")
    print("  结论：节点空闲时按 curr_ser_offset 轮询：B1 → B2 → B3 → B1 → B2 → B3。")


def demo_busy_skip(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ② 容量感知 busy 跳过 + 全忙 503（capacity=1，Barrier 同时发 4 个请求） =====")
    bep.capacity = 1
    nodes["B1"].delay, nodes["B2"].delay, nodes["B3"].delay = 0.8, 0.5, 0.5
    for node in nodes.values():
        node.max_inflight = 0
    bep.peak = 0
    url = bep.url + "/api/quant/backtest/condition_choose_stock"
    started = time.perf_counter()
    results = run_concurrent(4, lambda i: http_json("POST", url, {"seq": i + 1}))
    elapsed = time.perf_counter() - started
    ok = sorted(p.get("served_by", "?") for s, p in results if s == 200)
    fails = [(s, p.get("msg")) for s, p in results if s != 200]
    peaks = {name: nodes[name].max_inflight for name in ("B1", "B2", "B3")}
    print(f"  HTTP 200 × {len(ok)} 落到 {ok}；非 200={fails}；耗时 {elapsed:.2f}s；"
          f"网关在途峰值={bep.peak}；节点在途峰值={peaks}")
    print("  结论：选节点+占名额原子，不超发；全忙不排队立即 503（谁拿到 503 取决于抢锁顺序）。")


def demo_role_routing(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ③ 角色路由：/api/cache/... 只落到 cache_update 节点 =====")
    before = {name: nodes[name].served_count for name in ("B1", "B2", "B3")}
    status, payload = http_json("GET", bep.url + "/api/cache/read_from_cache")
    after = {name: nodes[name].served_count for name in ("B1", "B2", "B3")}
    print(f"  请求: HTTP {status} served_by={payload.get('served_by')} role={payload.get('role')}")
    print(f"  backtest 节点处理数：{before} → {after}（未变化）")
    print("  结论：按路径先分角色池再选节点；cache 请求只到 cache_update"
          "（真实 CacheForward 广播全部 cache_update）。")


def demo_count_vs_nocount(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ④ 计数路由 vs 不计数路由：/api/quant/backtest_param/* 不占负载 =====")
    bep.capacity = 10
    nodes["B1"].delay = nodes["B2"].delay = nodes["B3"].delay = 0.3
    cases = (
        ("A. backtest_param", "/api/quant/backtest_param/rotation_active"),
        ("B. backtest", "/api/quant/backtest/condition_choose_stock"),
    )
    for label, path in cases:
        for node in nodes.values():
            node.max_inflight = 0
        bep.peak = 0
        results = run_concurrent(5, lambda i, p=path: http_json("POST", bep.url + p, {"seq": i}))
        ok = sum(1 for status, _ in results if status == 200)
        served = dict(Counter(payload.get("served_by", "?") for _, payload in results))
        peaks = {name: nodes[name].max_inflight for name in ("B1", "B2", "B3")}
        print(f"  {label}: 5 并发 {path} → HTTP 200 × {ok}，served_by={served}")
        print(f"     网关 calc_req_count 峰值={bep.peak}；节点在途峰值={peaks}")
    print("  结论：参数查询不占负载（峰值 0），核心回测占负载；两者都会跳过 busy 节点。")
