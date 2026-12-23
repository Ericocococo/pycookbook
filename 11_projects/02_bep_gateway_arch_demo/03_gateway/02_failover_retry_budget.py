"""网关故障转移与重试预算：只对 504 换节点重试，并用令牌桶压制重试风暴。

Python 3.11+，仅用标准库：
    "$PY" 02_failover_retry_budget.py          # 直接运行演示
    "$PY" 02_failover_retry_budget.py --help   # 查看说明

演示（3 个 backtest 节点 B1/B2/B3 是线程内 HTTP 服务，网关 MiniBep 是进程内转发器）：
  ① 慢节点超时 / 节点断连 → 504 → 换节点重试成功；tried 排除已试节点
  ② 业务错误（HTTP 200 + status=-1）与后端 HTTP 500 原样透传，不重试
  ③ B2/B3 失效、B1 正常，连续 40 个请求：令牌桶把重试从无预算的 78 次压到 23 次
  ④ B2/B3 恢复，20 个成功请求把预算从 0.90 回补到 2.90（每次响应 +0.1）

对应 core/server/proxy.py：max_retries=3 含首次（max_attempts=min(3, 注册数)），
只对 status_code == 504 重试；令牌桶（真实 100.0/0.1）每次重试扣 1、最终响应回填 0.1。
教学简化：request_timeout=0.3s（真实 30s）；dead 节点收请求直接断连、不自动摘除。
"""

import argparse
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

HOST = "127.0.0.1"
MAX_RETRIES = 3
TIMEOUT = 0.3
BUDGET_MAX = 20.0
TOKEN_RATIO = 0.1
PATH = "/api/quant/backtest/condition_choose_stock"
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def force_utf8_stdio() -> None:
    """Windows 下管道/文件重定向默认走本地编码，统一切到 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _reply(self) -> None:
        owner = self.server.owner
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        status, payload = owner.handle(self.command, self.path, body)
        if status == 0:  # dead 节点：不写响应，直接断开连接
            return
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        except OSError:
            pass

    do_GET = do_POST = _reply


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


def _http_forward(method: str, url: str, body: bytes, timeout: float) -> tuple[int, dict, bool]:
    """转发一次：响应原样返回；连接失败/超时 → 504 且 need_check=True。"""
    req = urllib.request.Request(url, data=body or None, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with _OPENER.open(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8")), False
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8")), False
    except (TimeoutError, ConnectionError, urllib.error.URLError) as exc:
        reason = getattr(exc, "reason", exc)
        return 504, {"status": -1, "msg": f"HTTP Error: {reason}"}, True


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


def print_result(tag: str, r: ForwardResult) -> None:
    info = " ".join(f"{k}={v}" for k, v in r.payload.items())
    print(f"  {tag}: {' → '.join(r.trace)} | HTTP {r.status} {info} | attempts={r.attempts} "
          f"retries={r.attempts - 1} tried={r.tried} need_health_check={r.need_check} "
          f"budget={r.budget:.2f}")


def retries_without_budget(ok: list[bool], requests: int, max_retries: int) -> tuple[int, int]:
    """按同样轮询+exclude+max_attempts 推演无令牌桶时的 (总重试次数, 成功数)。"""
    total = len(ok)
    max_attempts = max(1, min(max_retries, total))
    offset = retries = success = 0
    for _ in range(requests):
        tried: set[int] = set()
        for attempt in range(max_attempts):
            while (index := offset % total) in tried:
                offset += 1
            offset += 1
            tried.add(index)
            if ok[index]:
                success += 1
                break
            retries += attempt + 1 < max_attempts  # 非最后一次尝试失败算一次重试
    return retries, success


def demo_failover(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ① 故障转移：慢节点超时 / 节点断连 → 504 → 换节点重试 =====")
    nodes["B2"].mode = "slow"
    bep.offset = 1  # 指针指向 B2
    print_result("A. slow 1.0s>0.3s", bep.forward("POST", PATH))
    nodes["B2"].mode = "dead"
    bep.offset = 1
    print_result("B. dead 直接断连", bep.forward("POST", PATH))
    bep.offset = 1
    skipped = bep.pick(exclude={nodes["B2"].url}).name
    print(f"  C. exclude 生效：指针指向 B2 时排除 B2 → pick={skipped}")
    print("  结论：slow/dead 都映射 504 并换节点重试；dead 节点仍在注册表里，摘除靠健康检查。")


def demo_no_retry(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ② 业务错误与后端 HTTP 500：原样透传，不重试 =====")
    nodes["B1"].mode = "biz_error"
    bep.offset = 0
    print_result("biz_error", bep.forward("POST", PATH))
    nodes["B1"].mode = "http_500"
    bep.offset = 0
    print_result("http_500", bep.forward("POST", PATH))
    print("  结论：重试只看 status_code == 504；200+status=-1 与 500 都 attempts=1。")


def demo_retry_storm(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ③ 重试风暴：B2/B3 宕机、B1 正常，连续 40 个请求 =====")
    nodes["B1"].mode = "ok"
    nodes["B2"].mode = nodes["B3"].mode = "dead"
    bep.offset = 0
    bep.retry_budget = BUDGET_MAX
    results = [bep.forward("POST", PATH) for _ in range(40)]
    success = sum(r.status == 200 for r in results)
    final_504 = sum(r.status == 504 for r in results)
    total_retries = sum(r.attempts - 1 for r in results)
    no_retries, no_success = retries_without_budget([True, False, False], 40, MAX_RETRIES)
    first_504 = next(i for i, r in enumerate(results, 1) if r.status == 504)
    for index in (1, 2, first_504, 40):
        print_result(f"请求 #{index:02d}", results[index - 1])
    print(f"  汇总（40 个请求）：200 × {success}，504 × {final_504}，总重试={total_retries}，"
          f"预算 {BUDGET_MAX:.2f} → {bep.retry_budget:.2f}")
    print(f"  无预算对照（同轮询+exclude 推演）：总重试={no_retries}，{no_success} 个 200")
    print("  结论：令牌桶把重试从 78 次压到 23 次，代价是部分请求快速 504；响应仍回填 0.1。")


def demo_recovery(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ④ 恢复回补：B2/B3 恢复，20 个成功请求把预算补回来 =====")
    nodes["B2"].mode = nodes["B3"].mode = "ok"
    budget_before = bep.retry_budget
    statuses = [bep.forward("POST", PATH).status for _ in range(20)]
    print(f"  20 个请求：HTTP 200 × {statuses.count(200)}；预算 {budget_before:.2f} → "
          f"{bep.retry_budget:.2f}（+{bep.retry_budget - budget_before:.2f}，每次响应 +0.1）")
    print("  结论：预算渐进回补，约 10 次成功才补回 1 个可重试令牌，避免抖动期立刻回到风暴。")


def run_demo() -> int:
    nodes: dict[str, BackendNode] = {}
    try:
        nodes = {name: BackendNode(name) for name in ("B1", "B2", "B3")}
        bep = MiniBep(list(nodes.values()))
        print("03_gateway / 02 故障转移与重试预算：只重试 504 + 换节点 + 令牌桶压制放大")
        print(f"注册节点数={len(bep.servers)}，max_retries={MAX_RETRIES}，"
              f"request_timeout={TIMEOUT}s，令牌桶={BUDGET_MAX}/{TOKEN_RATIO}（真实 100.0/0.1）")
        for demo in (demo_failover, demo_no_retry, demo_retry_storm, demo_recovery):
            demo(nodes, bep)
        print("\n总结：只对 504 换节点重试；max_retries=3 含首次；扣令牌防放大，响应回填 0.1。")
        return 0
    finally:
        for node in nodes.values():
            node.stop()
        print("已清理：3 个节点服务均已停止（daemon 线程随进程退出）。")


def main() -> int:
    force_utf8_stdio()
    argparse.ArgumentParser(description="演示网关故障转移、504 重试与令牌桶预算").parse_args()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
