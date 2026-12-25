"""05_full_system 内部模块：场景 ①–④（入口转发、状态聚合、metrics 聚合、节点掉线故障转移）。"""
import time

from common import http_get, http_post, wait_until
from demo_context import ALIVE, BES_IDS, CMS_IDS, section
from system_utils import PREV_QUOTE_DATE


def s1_entry(demo):
    section("① 入口转发与注册 403：entry 静态分流 → gateway 轮询 3 台 bes")
    results = [demo.compute(i) for i in range(6)]
    served = [by for _, by in results]
    demo.expect(all(s == 200 for s, _ in results)
                and all(served.count(u) == 2 for u in BES_IDS),
                f"6 次回测 served_by={served}，轮询覆盖 3 台 bes 各 2 次")
    health = http_get(f"{demo.entry.base_url}/health", timeout=3.0)
    reg = http_post(f"{demo.entry.base_url}/api/register_server",
                    {"server_type": "backtest", "server_port": 9999}, timeout=3.0)
    demo.expect(health.status == 404 and reg.status == 403,
                f"GET /health → {health.status}；POST /api/register_server → {reg.status}")


def s2_status(demo):
    section("② 状态聚合：GET /api/status + GET /api/bes/status/quote")
    status, data = demo.status()
    infos = [item.get("info") or {} for item in data.values()]
    roles = {r: sum(i.get("server_type") == r for i in infos)
             for r in ("backtest", "cache_update")}
    ids = {i.get("node_id") for i in infos}
    demo.expect(status == 200 and roles == {"backtest": 3, "cache_update": 2}
                and ids == set(BES_IDS) | set(CMS_IDS),
                f"聚合 {len(data)} 个节点={roles}（不含 bep），node_id 稳定")
    bdata = (http_get(f"{demo.entry.base_url}/api/bes/status/quote", timeout=3.0).json()
             or {}).get("data") or {}
    quotes = [(item.get("data") or {}).get("quote_max_date") for item in bdata.values()]
    demo.expect(len(bdata) == 3 and all(v == PREV_QUOTE_DATE for v in quotes),
                f"广播 /api/bes/status/quote → {len(bdata)} 台 bes，date={quotes}")


def s3_metrics(demo):
    section("③ metrics 聚合：GET /metrics → center 抓取 backtest + proxy")
    resp = http_get(f"{demo.entry.base_url}/metrics", timeout=5.0)
    text = resp.body.decode("utf-8", errors="replace")
    lines = text.splitlines()
    up = [line for line in lines if line.startswith("up{")]
    helps = [line.split()[2] for line in lines if line.startswith("# HELP ")]
    types = [line.split()[2] for line in lines if line.startswith("# TYPE ")]
    samples = [line for line in lines if "instance=" in line and not line.startswith("up{")]
    print("  " + "\n  ".join(up))
    print(f"  样本示例：{samples[0] if samples else '(空)'}")
    demo.expect(resp.status == 200 and len(up) == 4 and all(x.endswith(" 1") for x in up),
                "up 覆盖 3 台 bes + 1 台 bep 且全部可达")
    demo.expect(len(helps) == len(set(helps)) and len(types) == len(set(types))
                and "cms.node-" not in text
                and all('server_type="' in line for line in samples),
                f"metric={sorted(set(helps))}；HELP/TYPE 去重、样本注入标签、cms 不纳入")


def s4_failover(demo):
    section("④ 节点掉线故障转移：停 bes-2 → 心跳超时 + 健康检查摘除 → gateway 刷新")
    target = "bes.node-hq-2:8081"
    target_url = demo.bes[target].base_url
    demo.bes[target].stop()
    t0 = time.monotonic()
    removed = wait_until(
        lambda: all(s["server_url"] != target_url for s in demo.center.servers("backtest"))
        and all(s["server_url"] != target_url for s in demo.gateway.local_servers("backtest")),
        timeout=5.0)
    demo.expect(removed, f"{time.monotonic() - t0:.2f}s 内 bes-2 从 center 与 gateway 摘除")
    results = [demo.compute(i) for i in range(6)]
    served = [by for _, by in results]
    demo.expect(all(s == 200 for s, _ in results) and set(served) == set(ALIVE),
                f"停后 6 次请求只落剩余 2 台 bes：{served}")
    status, data = demo.status()
    ids = {item.get("info", {}).get("node_id") for item in data.values()}
    demo.expect(status == 200 and len(data) == 4 and target not in ids,
                f"/api/status 聚合 {len(data)} 个节点，不再包含 bes-2")
