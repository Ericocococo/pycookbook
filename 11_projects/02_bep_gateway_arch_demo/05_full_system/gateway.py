"""05_full_system 内部模块：逻辑 bep（Gateway）：拉列表、转发与重试、聚合广播、自注册。"""
import json
import threading

from common import http, http_get
from system_utils import (
    COMPUTE_PREFIXES,
    decode,
    err,
    make_handler,
    ok,
    start_heartbeat,
    start_server,
    stop_server,
)

# ---------------------------------------------------------------- bep 网关
class Gateway:
    """逻辑 bep：拉列表（失败保留 last-good）、轮询转发、504 重试、聚合/广播、自注册 proxy。"""
    def __init__(self, center_url, node_id="bep.node-hq-1:8080", pull_interval=0.3):
        self.center_url, self.node_id = center_url.rstrip("/"), node_id
        self.pull_interval = pull_interval
        self.servers = {}
        self._offset = self.requests_total = self.pull_fail_count = 0
        self._stop, self._hb_stop = threading.Event(), threading.Event()
        self._hb_thread = self._pull_thread = self._server = self._thread = None
        self.base_url = ""
    def start(self):
        self._server, self._thread, self.base_url = start_server(make_handler(self._handle))
        payload = {"server_host": "127.0.0.1", "server_type": "proxy", "node_id": self.node_id,
                   "server_port": self._server.server_address[1]}
        self._hb_thread = start_heartbeat(self.center_url, payload, self._hb_stop)
        self._pull_thread = threading.Thread(target=self._pull_loop, daemon=True)
        self._pull_thread.start()
        return self
    def stop(self):
        self._stop.set()
        self._pull_thread.join(timeout=2.0)
        self._hb_stop.set()
        self._hb_thread.join(timeout=2.0)
        stop_server(self._server, self._thread)
        self._server = self._thread = None
    def local_servers(self, server_type=None):
        return [dict(s) for s in list(self.servers.values())
                if server_type is None or s["server_type"] == server_type]
    def _pull_loop(self):
        while not self._stop.is_set():
            try:
                self._pull_once()
            except Exception:  # 拉取失败保留 last-good；真实代码会清空并导致 503
                self.pull_fail_count += 1
            self._stop.wait(self.pull_interval)
    def _pull_once(self):
        resp = http_get(f"{self.center_url}/api/server/query_server_list", timeout=0.5)
        payload = resp.json() if resp.status == 200 else None
        if not isinstance(payload, dict) or payload.get("status") != 0:
            raise ValueError(resp.error or f"invalid pull response HTTP {resp.status}")
        servers = payload.get("data", {}).get("servers")
        if not isinstance(servers, list) or not servers:
            raise ValueError("empty server list")
        incoming = {}
        for s in servers:
            url = s.get("server_url", "") if isinstance(s, dict) else ""
            if s.get("server_type") != "proxy" and url.startswith(("http://", "https://")):
                incoming[url] = {"server_url": url, "server_type": s["server_type"],
                                 "node_id": str(s.get("node_id") or url)}
        if not incoming:
            raise ValueError("no valid servers")
        self.servers = incoming
    def _forward(self, path, method, query, body, headers):
        self.requests_total += 1
        backtests = self.local_servers("backtest")
        attempts = max(1, min(3, len(backtests)))
        tried = set()
        status, resp_body = 503, json.dumps(err("No available backend servers")).encode()
        for attempt in range(attempts):
            pool = [s for s in backtests if s["server_url"] not in tried]
            if not pool:
                break
            self._offset += 1
            rec = pool[(self._offset - 1) % len(pool)]
            tried.add(rec["server_url"])
            target = rec["server_url"] + path + (f"?{query}" if method == "GET" and query else "")
            result = http(method, target, body if method == "POST" else None, headers, timeout=0.8)
            if result.status is None:
                status = 504 if result.error.startswith(("timeout", "connect")) else 502
                resp_body = json.dumps(err(f"Proxy Error: {result.error}")).encode()
            else:
                status, resp_body = result.status, result.body
            if status != 504 or attempt + 1 == attempts:
                break
        return status, resp_body
    def _aggregate_status(self):
        results = {}
        for s in self.local_servers():
            resp = http_get(f"{s['server_url']}/api/status", timeout=1.0)
            detail = resp.json() if resp.status == 200 else None
            results[s["server_url"]] = {
                "info": {"server_type": s["server_type"], "node_id": s["node_id"]},
                "detail": detail or err(resp.error or f"HTTP {resp.status}")}
        return ok(results)
    def _fanout(self, h, target_path, method, body):
        results = {s["server_url"]: decode(http(method, s["server_url"] + target_path,
                                                body if method == "POST" else None))
                   for s in self.local_servers("backtest")}
        h.send_json(ok(results))
    def metrics_text(self):
        return ("# HELP bepdemo_proxy_requests_total Total compute requests handled by gateway.\n"
                "# TYPE bepdemo_proxy_requests_total counter\n"
                f"bepdemo_proxy_requests_total {self.requests_total}\n")
    def _handle(self, h, method):
        path, _, query = h.path.partition("?")
        body = h.read_body() if method == "POST" else b""
        if method == "GET" and path == "/health":
            h.send_json(ok({"node_id": self.node_id}, "healthy"))
        elif method == "GET" and path == "/metrics":
            h.send_text(self.metrics_text())
        elif method == "GET" and path == "/api/status":
            h.send_json(self._aggregate_status())
        elif path.startswith("/api/bes/"):
            sub = path[len("/api/bes/"):]
            self._fanout(h, "/api/" + sub + (f"?{query}" if query else ""), method, body)
        elif method == "POST" and path == "/api/quote/reload":
            self._fanout(h, "/api/quote/reload", "POST", b"")
        elif path.startswith(COMPUTE_PREFIXES):
            status, resp_body = self._forward(path, method, query, body,
                                              dict(h.headers.items()))
            h.send_raw(resp_body, status)
        else:
            h.send_json(err(f"gateway: not found {path}"), 404)
