"""04_control_plane reload 栅栏 demo 内部模块：HTTP 客户端、分节打印与线程内 HTTP 服务。"""

import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def force_utf8_stdio():
    """Windows 下 stdout/stderr 重定向时默认本地编码（如 GBK），统一切到 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)


def http_json(method, url, payload=None, timeout=10.0):
    """发 JSON 请求（绕开系统代理），返回 (状态码, dict)；失败返回 (0, {"status": -1})。"""
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with _OPENER.open(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        return e.code, {"status": -1, "msg": f"HTTP {e.code}"}
    except Exception as e:  # URLError / 超时 / JSON 解析失败
        return 0, {"status": -1, "msg": str(e)}


def section(title):
    print(f"\n{'=' * 72}\n{title}\n{'=' * 72}")


class HttpService:
    """线程内 HTTP 服务：127.0.0.1 随机端口，dispatch(method, path, body) -> (code, obj)。"""

    def __init__(self, name, dispatch):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                return

            def _reply(self):
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
                code, obj = dispatch(self.command, self.path.split("?")[0], body)
                raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            do_GET = do_POST = _reply

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(
            target=self._server.serve_forever, kwargs={"poll_interval": 0.05},
            daemon=True, name=name,
        )
        self._thread.start()
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"

    def stop(self):
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=3)
