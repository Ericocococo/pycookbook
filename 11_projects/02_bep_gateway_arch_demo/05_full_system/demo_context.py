"""05_full_system 内部模块：演示上下文（Demo）：节点启停、检查记录与清理。"""
import time

from backend_node import BackendNode
from common import http_get, http_post, wait_until
from gateway import Gateway
from registry_center import RegistryCenter
from static_entry import StaticEntry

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
