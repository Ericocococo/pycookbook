"""03_gateway 故障转移 demo 内部模块：常量、UTF-8 输出、HTTP 处理器与单次转发。"""

import json
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler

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
