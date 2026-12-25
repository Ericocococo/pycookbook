"""02 注册中心内部模块：日志、HTTP 客户端、等待工具与线程内 HTTP 服务。"""

import json
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# 基线 dev_5.03 白名单仅内部三类；_OPENER 绕开系统代理，确保 127.0.0.1 直连
ALLOWED_SERVER_TYPES = ("backtest", "cache_update", "proxy")
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
_T0 = time.monotonic()
_LOG_LOCK = threading.Lock()
# ---------------- 通用工具：日志、HTTP 客户端、等待 ----------------
def force_utf8_stdio() -> None:
    """Windows 重定向时默认本地编码，统一改为 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

def log(tag: str, message: str) -> None:
    """带相对启动时间的时间线输出，多线程安全。"""
    with _LOG_LOCK:
        print(f"[t={time.monotonic() - _T0:5.2f}s] [{tag}] {message}", flush=True)

def http_json(method: str, url: str, payload=None, timeout: float = 1.0):
    """发 JSON 请求，返回 (状态码或 None, dict)；连接失败 / 超时返回 (None, None)。"""
    try:
        data = None if payload is None else json.dumps(payload).encode()
        headers = {} if payload is None else {"Content-Type": "application/json"}
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        with _OPENER.open(request, timeout=timeout) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, {}
    except (OSError, ValueError):
        return None, None

def wait_until(predicate, timeout: float, interval: float = 0.05) -> bool:
    """轮询等待条件成立，返回是否在超时前成立。"""
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        time.sleep(interval)
    return predicate()

def node_ids(records) -> list[str]:
    return sorted(record["node_id"] for record in records)

# ---------------- HTTP 基础设施：线程内服务 + 公共 JSON handler ----------------
class _Server(ThreadingHTTPServer):
    """线程内 HTTP 服务：daemon 线程，静默断连噪声。"""
    daemon_threads = allow_reuse_address = True
    def handle_error(self, request, client_address): return

class _Handler(BaseHTTPRequestHandler):
    """公共 handler：关闭访问日志，GET / POST 交给 owner.handle。"""
    def log_message(self, format, *args): return
    def do_GET(self):
        self._reply(*self.server.owner.handle(self.path.split("?", 1)[0], None))
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self._reply(*self.server.owner.handle(self.path.split("?", 1)[0],
                                              json.loads(raw) if raw else {}))
    def _reply(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def start_http(owner):
    server = _Server(("127.0.0.1", 0), _Handler)
    server.owner = owner
    thread = threading.Thread(target=lambda: server.serve_forever(0.05), daemon=True)
    thread.start()
    return server, thread

def stop_http(server, thread) -> None:
    server.shutdown()
    server.server_close()
    thread.join(timeout=2.0)
