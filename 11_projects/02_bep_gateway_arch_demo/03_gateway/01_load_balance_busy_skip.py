"""网关负载均衡：轮询 + 容量感知 busy 跳过 + 全忙 503 + 角色路由。

Python 3.11+，仅用标准库：
    "$PY" 01_load_balance_busy_skip.py          # 直接运行演示
    "$PY" 01_load_balance_busy_skip.py --help   # 查看说明

演示（3 个 backtest 节点 B1/B2/B3 + 1 个 cache_update 节点 CM1，线程内 HTTP）：
  ① 6 个顺序核心回测请求 → 轮询均分 B1/B2/B3（各 2 个）
  ② capacity=1 + Barrier 同时 4 个核心请求 → 3 个 200 各占一个节点，1 个 503
  ③ GET /api/cache/read_from_cache → 只落到 cache_update 节点 CM1
  ④ 5 并发 backtest_param/* 不占负载（网关峰值 0）；5 并发 backtest/* 占负载

对应 core/server/proxy.py：check_server_is_busy 判 calc_req_count >= capacity；
get_next_backtest_server 轮询跳过 busy；forward count_load=True 时 +1、finally 减回。
教学简化：节点不做真实回测、容量按场景调整；cache 路由真实 CacheForward 广播全部
cache_update，这里简化为选一个节点。
"""

import argparse
import sys

from lb_common import force_utf8_stdio
from lb_components import BackendNode, MiniBep
from lb_scenarios import (
    demo_busy_skip,
    demo_count_vs_nocount,
    demo_role_routing,
    demo_round_robin,
)


def run_demo() -> int:
    nodes: dict[str, BackendNode] = {}
    bep: MiniBep | None = None
    try:
        for name, role in (("B1", "backtest"), ("B2", "backtest"),
                           ("B3", "backtest"), ("CM1", "cache_update")):
            nodes[name] = BackendNode(name, role)
        bep = MiniBep(list(nodes.values()))
        print("03_gateway / 01 负载均衡：轮询 + 容量感知 busy 跳过 + 全忙 503 + 角色路由")
        print(f"MiniBep 网关：{bep.url}（客户端只访问网关，不直连节点）")
        demos = (demo_round_robin, demo_busy_skip, demo_role_routing, demo_count_vs_nocount)
        for demo in demos:
            demo(nodes, bep)
        print("\n一句话总结：轮询只是起点；按业务在途容量跳过 busy、全忙快速 503、"
              "按角色分池，才是 bep 相对 nginx upstream 的增量。")
        return 0
    finally:
        if bep is not None:
            bep.stop()
        for node in nodes.values():
            node.stop()
        print("已清理：MiniBep 与 4 个节点服务均已停止。")


def main() -> int:
    force_utf8_stdio()
    args = argparse.ArgumentParser(description="演示网关负载均衡：轮询、busy 跳过、全忙 503").parse_args()
    print(f"[参数] {vars(args)}", flush=True)
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
