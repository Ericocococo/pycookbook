"""03_gateway 故障转移 demo 内部模块：模拟后端节点（BackendNode）与转发器（MiniBep）。"""

import threading
import time
from dataclasses import dataclass
from http.server import ThreadingHTTPServer
from types import SimpleNamespace

from failover_common import (
    BUDGET_MAX,
    HOST,
    MAX_RETRIES,
    TIMEOUT,
    TOKEN_RATIO,
    _Handler,
    _http_forward,
)


class BackendNode(ThreadingHTTPServer):
    """模拟 bes：模式可切 ok / slow / dead / biz_error / http_500。"""
    daemon_threads = allow_reuse_address = True

    def __init__(self, name: str, mode: str = "ok"):
        super().__init__((HOST, 0), _Handler)
        self.owner = self
        self.name, self.mode, self.slow_delay = name, mode, 1.0
        self.url = f"http://{HOST}:{self.server_address[1]}"
        self.thread = threading.Thread(target=self.serve_forever, daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.shutdown()
        self.server_close()
        self.thread.join(timeout=2)

    def handle(self, method: str, path: str, body: bytes) -> tuple[int, dict]:
        mode = self.mode  # 请求开始时的模式快照
        if mode == "slow":
            time.sleep(self.slow_delay)  # 超过网关 request_timeout → 504
            mode = "ok"
        if mode == "dead":
            return 0, {}
        if mode == "biz_error":
            return 200, {"status": -1, "msg": "业务错误", "served_by": self.name}
        if mode == "http_500":
            return 500, {"status": -1, "msg": "模拟后端内部错误", "served_by": self.name}
        return 200, {"status": 0, "served_by": self.name}


@dataclass
class ForwardResult:
    status: int
    payload: dict
    attempts: int
    tried: list[str]
    need_check: bool
    budget: float
    trace: list[str]


class MiniBep:
    """简化版 bep 转发器：对应 BacktestForwardProxy._do_forward + 重试令牌桶。"""
    def __init__(self, nodes: list[BackendNode]):
        self.lock = threading.Lock()
        self.servers = [SimpleNamespace(name=n.name, url=n.url, calc_req_count=0)
                        for n in nodes]
        self.offset = 0
        self.retry_budget = BUDGET_MAX  # 真实上限 100.0；演示缩到 20.0 便于 40 次内耗尽

    def pick(self, exclude: set[str] | None = None) -> SimpleNamespace:
        """轮询选节点，跳过 exclude 中已试节点（对应 get_next_backtest_server）。"""
        with self.lock:
            while True:
                server = self.servers[self.offset % len(self.servers)]
                self.offset += 1
                if not exclude or server.url not in exclude:
                    return server

    def forward(self, method: str, path: str, body: bytes = b"") -> ForwardResult:
        """转发主循环：只对 504 重试、换节点、重试前扣令牌、拿到最终响应回填令牌。"""
        max_attempts = max(1, min(MAX_RETRIES, len(self.servers)))
        tried_urls: set[str] = set()
        tried_names: list[str] = []
        trace: list[str] = []
        need_check = False
        for attempt in range(max_attempts):
            server = self.pick(exclude=tried_urls)
            tried_urls.add(server.url)
            tried_names.append(server.name)
            with self.lock:
                server.calc_req_count += 1
            try:
                status, payload, check = _http_forward(method, server.url + path, body, TIMEOUT)
            finally:
                with self.lock:
                    server.calc_req_count -= 1
            need_check = need_check or check
            trace.append(f"{server.name}:{status}")
            if status == 504 and attempt + 1 < max_attempts:
                if self.retry_budget >= 1.0:
                    self.retry_budget -= 1.0  # 对应 try_consume_retry_budget
                    continue
                trace.append(f"预算不足({self.retry_budget:.2f})")
            # 只有写回客户端的最终响应才回填 0.1（对应 refill_retry_budget），封顶上限
            self.retry_budget = min(BUDGET_MAX, self.retry_budget + TOKEN_RATIO)
            return ForwardResult(status, payload, attempt + 1, tried_names,
                                 need_check, self.retry_budget, trace)
