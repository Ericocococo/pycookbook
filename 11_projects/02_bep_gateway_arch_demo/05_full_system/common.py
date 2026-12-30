"""05_full_system 公共底座：UTF-8 stdio、线程 HTTP 服务、绕代理 HTTP 客户端与等待工具。"""
import json
import sys
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # 绕开系统代理
_SKIP = {"host", "connection", "content-length", "transfer-encoding", "keep-alive",
         "accept-encoding"}

def force_utf8_stdio() -> None:
    """Windows 下把 stdout/stderr 改为 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")

class HttpResult:
    """一次 HTTP 调用结果；status=None 表示没拿到 HTTP 响应。"""
    def __init__(self, status, body=b"", headers=None, error=""):
        self.status, self.body, self.error = status, body, error
        self.headers = {k.lower(): v for k, v in (headers or {}).items()}
    def json(self):
        try:
            return json.loads(self.body.decode("utf-8")) if self.body else None
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None

def http(method, url, body=None, headers=None, timeout=3.0):
    """发一次 HTTP 请求，不抛异常；error 前缀 connect/timeout/other 供网关区分 504/502。"""
    hs = {k: v for k, v in (headers or {}).items() if k.lower() not in _SKIP}
    data = body.encode("utf-8") if isinstance(body, str) else body
    try:
        req = urllib.request.Request(url, data=data, headers=hs, method=method.upper())
        with _OPENER.open(req, timeout=timeout) as resp:
            return HttpResult(resp.status, resp.read(), dict(resp.headers.items()))
    except urllib.error.HTTPError as exc:
        return HttpResult(exc.code, exc.read(), dict(exc.headers or {}))
    except Exception as exc:
        cause = exc.reason if isinstance(exc, urllib.error.URLError) else exc
        kind = ("timeout" if isinstance(cause, TimeoutError)
                else "connect" if isinstance(cause, OSError) else "other")
        return HttpResult(None, error=f"{kind}: {cause}")

def http_get(url, timeout=3.0):
    return http("GET", url, timeout=timeout)

def http_post(url, payload=None, timeout=3.0, headers=None):
    """dict/list 自动转 JSON，bytes/str 原样发送。"""
    hs = dict(headers or {})
    if isinstance(payload, (dict, list)):
        payload = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        hs.setdefault("Content-Type", "application/json")
    elif isinstance(payload, str):
        payload = payload.encode("utf-8")
    return http("POST", url, payload, hs, timeout)

class JsonHandler(BaseHTTPRequestHandler):
    """共用处理器：静默日志、JSON/文本响应、读体。"""
    protocol_version = "HTTP/1.1"
    def log_message(self, fmt, *args):
        """禁用默认访问日志：fmt 是 format 的缩写，指格式字符串；*args 是填充参数。"""
    def read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n > 0 else b""
    def send_raw(self, body, status=200, ctype="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)
    def send_json(self, payload, status=200):
        self.send_raw(json.dumps(payload, ensure_ascii=False).encode("utf-8"), status)
    def send_text(self, text, status=200):
        self.send_raw(text.encode("utf-8"), status, "text/plain; charset=utf-8")

class ThreadedHTTPServer(ThreadingHTTPServer):
    """每请求一线程的 HTTP 服务。"""
    daemon_threads = True
    allow_reuse_address = True

def wait_until(predicate, timeout=5.0, interval=0.05):
    """轮询 predicate 直到为真或超时。"""
    deadline = time.monotonic() + timeout
    while not predicate():
        if time.monotonic() >= deadline:
            return False
        time.sleep(interval)
    return True
