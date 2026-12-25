"""05_full_system 内部模块：场景 ⑤–⑧（reload 栅栏、T0 推送扇出、新节点上线、停注册中心）。"""
import time

from backend_node import BackendNode
from common import http_post, wait_until
from demo_context import ALIVE, BES4_ID, section
from system_utils import TRADE_DATE


def s5_barrier(demo):
    section("⑤ 夜间 reload 栅栏：2 台 cms 都上报后，center 才通知存活 bes update_daily")
    cms1, cms2 = demo.cms["cms.node-hq-1:8070"], demo.cms["cms.node-hq-2:8070"]
    r1 = cms1.report_daily_done(demo.center.base_url, TRADE_DATE)
    d1 = (r1.json() or {}).get("data") or {}
    demo.expect(d1.get("triggered") is False and d1.get("pending") == [cms2.node_id],
                f"cms-1 上报：triggered={d1.get('triggered')} pending={d1.get('pending')}")
    r2 = cms2.report_daily_done(demo.center.base_url, TRADE_DATE)
    d2 = (r2.json() or {}).get("data") or {}
    demo.expect(d2.get("triggered") is True and d2.get("pending") == [],
                f"cms-2 上报：triggered={d2.get('triggered')} pending={d2.get('pending')}")
    snaps = {uid: demo.bes[uid].snapshot() for uid in ALIVE}
    for uid, snap in snaps.items():
        print(f"  {uid}: last_update={snap['last_update_date']} "
              f"quote_max={snap['quote_max_date']} count={snap['update_daily_count']}")
    demo.expect(all(s["last_update_date"] == TRADE_DATE and s["quote_max_date"] == TRADE_DATE
                    for s in snaps.values())
                and demo.bes["bes.node-hq-2:8081"].snapshot()["last_update_date"] is None,
                "存活 bes 日期推进到新交易日，已下线 bes-2 未被改写")
    r3 = cms1.report_daily_done(demo.center.base_url, TRADE_DATE)
    d3 = (r3.json() or {}).get("data") or {}
    demo.expect(d3.get("triggered") is False,
                f"重复上报 triggered={d3.get('triggered')}，不重复扇出")


def s6_push(demo):
    section("⑥ T0 推送索引扇出：POST center /api/push_index → 全部存活 bes")
    date = TRADE_DATE.replace("-", "")
    updated_at = f"{TRADE_DATE} 17:00:00"
    body = b"PAR1-bep-demo-today-index"
    resp = http_post(f"{demo.center.base_url}/api/push_index?kind=index&date={date}",
                     body, timeout=3.0,
                     headers={"Content-Type": "application/octet-stream",
                              "X-Updated-At": updated_at})
    data = (resp.json() or {}).get("data") or {}
    pushes = [demo.bes[uid].snapshot()["last_push"] or {} for uid in ALIVE]
    print(f"  last_push={pushes}")
    demo.expect(resp.status == 200 and len(data) == 2
                and all(p.get("date") == date and p.get("bytes") == len(body)
                        and p.get("updated_at") == updated_at for p in pushes),
                f"扇出 {len(data)} 台存活 bes，kind/date/X-Updated-At/{len(body)} 字节齐全")


def s7_new_node(demo):
    section("⑦ 新节点上线：启动 bes-4 → 注册 → gateway 发现 → 参与轮询")
    node = BackendNode(BES4_ID, "backtest", demo.center.base_url).start()
    demo.bes[BES4_ID] = node
    t0 = time.monotonic()
    found = wait_until(
        lambda: any(s["server_url"] == node.base_url for s in demo.center.servers("backtest"))
        and any(s["server_url"] == node.base_url
                for s in demo.gateway.local_servers("backtest")), timeout=5.0)
    results = [demo.compute(i) for i in range(4)]
    served = [by for _, by in results]
    _, data = demo.status()
    counts = {t: len(demo.center.servers(t)) for t in ("backtest", "cache_update", "proxy")}
    demo.expect(found and all(s == 200 for s, _ in results)
                and set(served) == set(ALIVE) | {BES4_ID}
                and len(data) == 5 and counts == {"backtest": 3, "cache_update": 2, "proxy": 1},
                f"{time.monotonic() - t0:.2f}s 内被发现并参与轮询："
                f"served_by={served}，注册表={counts}")


def s8_center_down(demo):
    section("⑧ 注册中心不在热路径：停 center 后 gateway 用 last-good 继续转发")
    demo.center.stop()
    failed = wait_until(lambda: demo.gateway.pull_fail_count >= 2, timeout=4.0)
    gw_ids = [s["node_id"] for s in demo.gateway.local_servers("backtest")]
    results = [demo.compute(i) for i in range(2)]
    probe = http_post(f"{demo.center.base_url}/api/register_server",
                      {"server_type": "backtest", "server_port": 9999}, timeout=0.6)
    demo.expect(failed and len(gw_ids) == 3 and all(s == 200 for s, _ in results)
                and probe.status is None,
                f"拉取失败 {demo.gateway.pull_fail_count} 次仍保留 {len(gw_ids)} 台并转发成功；"
                f"新注册 status={probe.status}")
    print("  注意：demo 在拉取失败时保留 last-good；真实代码会清空列表并返回 503。")
