"""05_full_system 内部模块：模拟 nginx 入口（StaticEntry）：按路径静态分流。"""
from common import http
from system_utils import err, make_handler, start_server, stop_server

# ---------------------------------------------------------------- 入口（模拟 nginx）
class StaticEntry:
    """模拟 nginx：只按路径静态分流，并对注册接口直接 403。"""
    def __init__(self, center_url, gateway_url):
        self.center_url, self.gateway_url = center_url.rstrip("/"), gateway_url.rstrip("/")
        self._server = self._thread = None
        self.base_url = ""
    def start(self):
        self._server, self._thread, self.base_url = start_server(make_handler(self._handle))
        return self
    def stop(self):
        stop_server(self._server, self._thread)
        self._server = self._thread = None
    def _handle(self, h, method):
        path, _, query = h.path.partition("?")
        body = h.read_body() if method == "POST" else None
        if path == "/api/register_server":
            h.send_json(err("forbidden: /api/register_server is internal only"), 403)
        elif path == "/health" or path.startswith("/health/"):
            h.send_json(err(f"entry: not found {path}"), 404)
        elif path.startswith("/api") or path.startswith(("/config_center", "/metrics")):
            base = self.gateway_url if path.startswith("/api") else self.center_url
            result = http(method, base + path + (f"?{query}" if query else ""), body,
                          dict(h.headers.items()), timeout=10.0)
            if result.status is None:
                h.send_json(err(f"entry upstream error: {result.error}"),
                            504 if result.error.startswith("timeout") else 502)
            else:
                h.send_raw(result.body, result.status,
                           result.headers.get("content-type", "application/json; charset=utf-8"))
        else:
            h.send_json(err(f"entry: not found {path}"), 404)
