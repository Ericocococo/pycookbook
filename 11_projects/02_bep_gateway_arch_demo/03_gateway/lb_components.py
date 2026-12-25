"""03_gateway 负载均衡 demo 内部模块：后端节点（BackendNode）与简化版网关（MiniBep）。"""

import threading
import time
from types import SimpleNamespace
from urllib.parse import urlparse

from lb_common import _HttpService, _request


class BackendNode(_HttpService):
    def __init__(self, name: str, role: str, delay: float = 0.02):
        self.name, self.role, self.delay = name, role, delay
        self.lock = threading.Lock()
        self.inflight = self.max_inflight = self.served_count = 0
        super().__init__()

    def handle(self, method: str, path: str, body: bytes) -> tuple[int, dict]:
        with self.lock:
            self.inflight += 1
            self.served_count += 1
            self.max_inflight = max(self.max_inflight, self.inflight)
        try:
            time.sleep(self.delay)
        finally:
            with self.lock:
                self.inflight -= 1
        return 200, {"status": 0, "served_by": self.name, "role": self.role}


class MiniBep(_HttpService):
    """简化版 bep：按角色分池，轮询选节点，跳过 busy；全忙返回 503。"""
    def __init__(self, nodes: list[BackendNode], capacity: int = 2):
        self.lock = threading.Lock()
        self.capacity = capacity
        # 网关视角的节点状态：name / url / calc_req_count（在途业务计数）
        self.servers: dict[str, list[SimpleNamespace]] = {}
        for node in nodes:
            state = SimpleNamespace(name=node.name, url=node.url, calc_req_count=0)
            self.servers.setdefault(node.role, []).append(state)
        self.offsets = {role: 0 for role in self.servers}
        self.peak = 0
        super().__init__()

    def pick(self, role: str, count_load: bool = False) -> SimpleNamespace | None:
        """轮询跳过 busy；count_load=True 时在同一把锁内占名额（选节点+占名额原子）。"""
        with self.lock:
            servers = self.servers.get(role, [])
            for _ in range(len(servers)):
                server = servers[self.offsets[role] % len(servers)]
                self.offsets[role] += 1
                if server.calc_req_count >= self.capacity:
                    continue
                if count_load:
                    server.calc_req_count += 1
                    total = sum(s.calc_req_count for g in self.servers.values() for s in g)
                    self.peak = max(self.peak, total)
                return server
            return None

    def handle(self, method: str, path: str, body: bytes) -> tuple[int, dict]:
        route = urlparse(path).path
        if route.startswith("/api/quant/backtest_param/"):
            role, count_load = "backtest", False  # 真实路由表该前缀排在 backtest/ 之前
        elif route.startswith("/api/quant/backtest/"):
            role, count_load = "backtest", True
        elif route.startswith("/api/cache/"):
            role, count_load = "cache_update", False
        else:
            return 404, {"status": -1, "msg": f"未配置路由: {route}"}
        server = self.pick(role, count_load=count_load)
        if server is None:
            has_servers = bool(self.servers.get(role))
            msg = "backend server busy" if has_servers else "No available backend servers"
            return 503, {"status": -1, "msg": msg}
        try:
            return _request(method, server.url + path, body)
        finally:
            if count_load:
                with self.lock:
                    server.calc_req_count = max(0, server.calc_req_count - 1)
