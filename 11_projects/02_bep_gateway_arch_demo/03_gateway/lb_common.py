"""03_gateway 负载均衡 demo 内部模块：HTTP 基础设施、请求工具与并发工具。"""

import json
import sys
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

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
