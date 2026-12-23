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
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from urllib.parse import urlparse

HOST = "127.0.0.1"
TIMEOUT = 10.0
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


class _HttpService(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self) -> None:
        super().__init__((HOST, 0), _Handler)
        self.owner = self
        self.url = f"http://{HOST}:{self.server_address[1]}"
        self.thread = threading.Thread(
            target=self.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        )
        self.thread.start()

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)
    def stop(self) -> None:
        self.shutdown()
        self.server_close()
        self.thread.join(timeout=2)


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


def _request(method: str, url: str, body: bytes) -> tuple[int, dict]:
    """HTTP JSON 请求（绕开系统代理）；网关转发与演示客户端共用。"""
    req = urllib.request.Request(url, data=body or None, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with _OPENER.open(req, timeout=TIMEOUT) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def http_json(method: str, url: str, payload: dict | None = None) -> tuple[int, dict]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else b""
    return _request(method, url, body)


def run_concurrent(count: int, func) -> list[tuple[int, dict]]:
    """用 Barrier 让 count 个请求尽量同时出发，按原顺序返回结果。"""
    barrier = threading.Barrier(count)

    def task(index: int) -> tuple[int, dict]:
        barrier.wait(timeout=5)
        return func(index)

    with ThreadPoolExecutor(max_workers=count) as pool:
        return list(pool.map(task, range(count)))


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
    argparse.ArgumentParser(description="演示网关负载均衡：轮询、busy 跳过、全忙 503").parse_args()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
