"""run_demo.py — 05 全系统 mini 版：一条命令跑通 8 个场景（顺序见各场景标题）。
对应 quant.core.frame：nginx.conf → StaticEntry；proxy.py → Gateway/RegistryCenter；
service.py、cache_update_service → BackendNode。用法："$PY" run_demo.py [--help]
"""
import argparse
import sys
import time

from common import force_utf8_stdio, http_get, http_post, wait_until
from mini_system import (
    PREV_QUOTE_DATE,
    TRADE_DATE,
    BackendNode,
    Gateway,
    RegistryCenter,
    StaticEntry,
)

BES_IDS = ("bes.node-hq-1:8081", "bes.node-hq-2:8081", "bes.node-hq-3:8081")
BES4_ID = "bes.node-hq-4:8081"
CMS_IDS = ("cms.node-hq-1:8070", "cms.node-hq-2:8070")
BEP_ID = "bep.node-hq-1:8080"
ALIVE = ("bes.node-hq-1:8081", "bes.node-hq-3:8081")

def section(title):
    print(f"\n{'=' * 72}\n{title}\n{'=' * 72}")

class Demo:
    """持有全部逻辑节点，按场景顺序驱动并统一清理。"""
    def __init__(self):
        self.center = self.gateway = self.entry = None
        self.bes, self.cms, self.checks = {}, {}, []
        self.started = time.monotonic()
    def expect(self, cond, msg):
        self.checks.append((bool(cond), msg))
        print(f"  [{'通过' if cond else '失败'}] {msg}")
    def start(self):
        center = self.center = RegistryCenter().start()
        self.bes = {u: BackendNode(u, "backtest", center.base_url).start() for u in BES_IDS}
        self.cms = {u: BackendNode(u, "cache_update", center.base_url).start() for u in CMS_IDS}
        self.gateway = Gateway(center.base_url, node_id=BEP_ID).start()
        self.entry = StaticEntry(center.base_url, self.gateway.base_url).start()
        ready = wait_until(lambda: len(self.center.servers()) == 6
                           and len(self.gateway.local_servers()) == 5, timeout=6.0)
        if not ready:
            raise RuntimeError("启动等待超时：center 注册或 gateway 拉取未完成")
    def cleanup(self):
        nodes = (self.entry, self.gateway, *self.bes.values(), *self.cms.values(), self.center)
        for node in nodes:
            if node is not None:
                node.stop()
        print("\n[清理] 已停止 entry / gateway / bes / cms / center。")
    def print_topology(self):
        counts = {t: len(self.center.servers(t)) for t in ("backtest", "cache_update", "proxy")}
        print(f"启动完成（约 {time.monotonic() - self.started:.2f}s）：entry={self.entry.base_url}")
        print(f"  gateway={self.gateway.base_url}  center={self.center.base_url}  注册表={counts}")
    def compute(self, i):
        resp = http_post(f"{self.entry.base_url}/api/quant/backtest/condition_choose_stock",
                         {"q": "demo", "i": i}, timeout=3.0)
        return resp.status, ((resp.json() or {}).get("data") or {}).get("served_by", "?")
    def status(self):
        resp = http_get(f"{self.entry.base_url}/api/status", timeout=5.0)
        return resp.status, (resp.json() or {}).get("data") or {}

    def s1_entry(self):
        section("① 入口转发与注册 403：entry 静态分流 → gateway 轮询 3 台 bes")
        results = [self.compute(i) for i in range(6)]
        served = [by for _, by in results]
        self.expect(all(s == 200 for s, _ in results)
                    and all(served.count(u) == 2 for u in BES_IDS),
                    f"6 次回测 served_by={served}，轮询覆盖 3 台 bes 各 2 次")
        health = http_get(f"{self.entry.base_url}/health", timeout=3.0)
        reg = http_post(f"{self.entry.base_url}/api/register_server",
                        {"server_type": "backtest", "server_port": 9999}, timeout=3.0)
        self.expect(health.status == 404 and reg.status == 403,
                    f"GET /health → {health.status}；POST /api/register_server → {reg.status}")

    def s2_status(self):
        section("② 状态聚合：GET /api/status + GET /api/bes/status/quote")
        status, data = self.status()
        infos = [item.get("info") or {} for item in data.values()]
        roles = {r: sum(i.get("server_type") == r for i in infos)
                 for r in ("backtest", "cache_update")}
        ids = {i.get("node_id") for i in infos}
        self.expect(status == 200 and roles == {"backtest": 3, "cache_update": 2}
                    and ids == set(BES_IDS) | set(CMS_IDS),
                    f"聚合 {len(data)} 个节点={roles}（不含 bep），node_id 稳定")
        bdata = (http_get(f"{self.entry.base_url}/api/bes/status/quote", timeout=3.0).json()
                 or {}).get("data") or {}
        quotes = [(item.get("data") or {}).get("quote_max_date") for item in bdata.values()]
        self.expect(len(bdata) == 3 and all(v == PREV_QUOTE_DATE for v in quotes),
                    f"广播 /api/bes/status/quote → {len(bdata)} 台 bes，date={quotes}")

    def s3_metrics(self):
        section("③ metrics 聚合：GET /metrics → center 抓取 backtest + proxy")
        resp = http_get(f"{self.entry.base_url}/metrics", timeout=5.0)
        text = resp.body.decode("utf-8", errors="replace")
        lines = text.splitlines()
        up = [line for line in lines if line.startswith("up{")]
        helps = [line.split()[2] for line in lines if line.startswith("# HELP ")]
        types = [line.split()[2] for line in lines if line.startswith("# TYPE ")]
        samples = [line for line in lines if "instance=" in line and not line.startswith("up{")]
        print("  " + "\n  ".join(up))
        print(f"  样本示例：{samples[0] if samples else '(空)'}")
        self.expect(resp.status == 200 and len(up) == 4 and all(x.endswith(" 1") for x in up),
                    "up 覆盖 3 台 bes + 1 台 bep 且全部可达")
        self.expect(len(helps) == len(set(helps)) and len(types) == len(set(types))
                    and "cms.node-" not in text
                    and all('server_type="' in line for line in samples),
                    f"metric={sorted(set(helps))}；HELP/TYPE 去重、样本注入标签、cms 不纳入")

    def s4_failover(self):
        section("④ 节点掉线故障转移：停 bes-2 → 心跳超时 + 健康检查摘除 → gateway 刷新")
        target = "bes.node-hq-2:8081"
        target_url = self.bes[target].base_url
        self.bes[target].stop()
        t0 = time.monotonic()
        removed = wait_until(
            lambda: all(s["server_url"] != target_url for s in self.center.servers("backtest"))
            and all(s["server_url"] != target_url for s in self.gateway.local_servers("backtest")),
            timeout=5.0)
        self.expect(removed, f"{time.monotonic() - t0:.2f}s 内 bes-2 从 center 与 gateway 摘除")
        results = [self.compute(i) for i in range(6)]
        served = [by for _, by in results]
        self.expect(all(s == 200 for s, _ in results) and set(served) == set(ALIVE),
                    f"停后 6 次请求只落剩余 2 台 bes：{served}")
        status, data = self.status()
        ids = {item.get("info", {}).get("node_id") for item in data.values()}
        self.expect(status == 200 and len(data) == 4 and target not in ids,
                    f"/api/status 聚合 {len(data)} 个节点，不再包含 bes-2")

    def s5_barrier(self):
        section("⑤ 夜间 reload 栅栏：2 台 cms 都上报后，center 才通知存活 bes update_daily")
        cms1, cms2 = self.cms["cms.node-hq-1:8070"], self.cms["cms.node-hq-2:8070"]
        r1 = cms1.report_daily_done(self.center.base_url, TRADE_DATE)
        d1 = (r1.json() or {}).get("data") or {}
        self.expect(d1.get("triggered") is False and d1.get("pending") == [cms2.node_id],
                    f"cms-1 上报：triggered={d1.get('triggered')} pending={d1.get('pending')}")
        r2 = cms2.report_daily_done(self.center.base_url, TRADE_DATE)
        d2 = (r2.json() or {}).get("data") or {}
        self.expect(d2.get("triggered") is True and d2.get("pending") == [],
                    f"cms-2 上报：triggered={d2.get('triggered')} pending={d2.get('pending')}")
        snaps = {uid: self.bes[uid].snapshot() for uid in ALIVE}
        for uid, snap in snaps.items():
            print(f"  {uid}: last_update={snap['last_update_date']} "
                  f"quote_max={snap['quote_max_date']} count={snap['update_daily_count']}")
        self.expect(all(s["last_update_date"] == TRADE_DATE and s["quote_max_date"] == TRADE_DATE
                        for s in snaps.values())
                    and self.bes["bes.node-hq-2:8081"].snapshot()["last_update_date"] is None,
                    "存活 bes 日期推进到新交易日，已下线 bes-2 未被改写")
        r3 = cms1.report_daily_done(self.center.base_url, TRADE_DATE)
        d3 = (r3.json() or {}).get("data") or {}
        self.expect(d3.get("triggered") is False,
                    f"重复上报 triggered={d3.get('triggered')}，不重复扇出")

    def s6_push(self):
        section("⑥ T0 推送索引扇出：POST center /api/push_index → 全部存活 bes")
        date = TRADE_DATE.replace("-", "")
        updated_at = f"{TRADE_DATE} 17:00:00"
        body = b"PAR1-bep-demo-today-index"
        resp = http_post(f"{self.center.base_url}/api/push_index?kind=index&date={date}",
                         body, timeout=3.0,
                         headers={"Content-Type": "application/octet-stream",
                                  "X-Updated-At": updated_at})
        data = (resp.json() or {}).get("data") or {}
        pushes = [self.bes[uid].snapshot()["last_push"] or {} for uid in ALIVE]
        print(f"  last_push={pushes}")
        self.expect(resp.status == 200 and len(data) == 2
                    and all(p.get("date") == date and p.get("bytes") == len(body)
                            and p.get("updated_at") == updated_at for p in pushes),
                    f"扇出 {len(data)} 台存活 bes，kind/date/X-Updated-At/{len(body)} 字节齐全")

    def s7_new_node(self):
        section("⑦ 新节点上线：启动 bes-4 → 注册 → gateway 发现 → 参与轮询")
        node = BackendNode(BES4_ID, "backtest", self.center.base_url).start()
        self.bes[BES4_ID] = node
        t0 = time.monotonic()
        found = wait_until(
            lambda: any(s["server_url"] == node.base_url for s in self.center.servers("backtest"))
            and any(s["server_url"] == node.base_url
                    for s in self.gateway.local_servers("backtest")), timeout=5.0)
        results = [self.compute(i) for i in range(4)]
        served = [by for _, by in results]
        _, data = self.status()
        counts = {t: len(self.center.servers(t)) for t in ("backtest", "cache_update", "proxy")}
        self.expect(found and all(s == 200 for s, _ in results)
                    and set(served) == set(ALIVE) | {BES4_ID}
                    and len(data) == 5 and counts == {"backtest": 3, "cache_update": 2, "proxy": 1},
                    f"{time.monotonic() - t0:.2f}s 内被发现并参与轮询："
                    f"served_by={served}，注册表={counts}")

    def s8_center_down(self):
        section("⑧ 注册中心不在热路径：停 center 后 gateway 用 last-good 继续转发")
        self.center.stop()
        failed = wait_until(lambda: self.gateway.pull_fail_count >= 2, timeout=4.0)
        gw_ids = [s["node_id"] for s in self.gateway.local_servers("backtest")]
        results = [self.compute(i) for i in range(2)]
        probe = http_post(f"{self.center.base_url}/api/register_server",
                          {"server_type": "backtest", "server_port": 9999}, timeout=0.6)
        self.expect(failed and len(gw_ids) == 3 and all(s == 200 for s, _ in results)
                    and probe.status is None,
                    f"拉取失败 {self.gateway.pull_fail_count} 次仍保留 {len(gw_ids)} 台并转发成功；"
                    f"新注册 status={probe.status}")
        print("  注意：demo 在拉取失败时保留 last-good；真实代码会清空列表并返回 503。")

def main(argv=None):
    force_utf8_stdio()
    argparse.ArgumentParser(description="05 全系统 mini 版：8 个场景一条命令跑通").parse_args(argv)
    print("=" * 72)
    print("bep 网关架构学习 Demo · 05 全系统 mini 版（nginx → bep → bes，配套 be_center + cms）")
    print("=" * 72)
    demo = Demo()
    try:
        demo.start()
        demo.print_topology()
        for step in (demo.s1_entry, demo.s2_status, demo.s3_metrics, demo.s4_failover,
                     demo.s5_barrier, demo.s6_push, demo.s7_new_node, demo.s8_center_down):
            step()
    finally:
        demo.cleanup()
    elapsed = time.monotonic() - demo.started
    failed = [msg for ok, msg in demo.checks if not ok]
    print(f"\n全部场景完成：总耗时 {elapsed:.2f}s；校验 {len(demo.checks)} 项，"
          f"通过 {len(demo.checks) - len(failed)} 项，失败 {len(failed)} 项")
    for msg in failed:
        print(f"  - 失败项：{msg}")
    return 0 if not failed else 1

if __name__ == "__main__":
    sys.exit(main())
