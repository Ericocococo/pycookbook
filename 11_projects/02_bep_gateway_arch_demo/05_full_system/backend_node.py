"""05_full_system 内部模块：业务节点 BackendNode（bes 计算 / cms 数据刷新上报）。"""
import threading

from common import http_post
from system_utils import (
    COMPUTE_PREFIXES,
    PREV_QUOTE_DATE,
    TRADE_DATE,
    err,
    make_handler,
    ok,
    query_value,
    start_heartbeat,
    start_server,
    stop_server,
)

# ---------------------------------------------------------------- bes / cms
class BackendNode:
    """业务节点 bes（role=backtest）或 cms（role=cache_update）。"""
    def __init__(self, node_id, role="backtest", center_url=""):
        self.node_id, self.role, self.center_url = node_id, role, center_url
        self.served_count = self.update_daily_count = 0
        self.quote_max_date = PREV_QUOTE_DATE if role == "backtest" else None
        self.last_update_date = self.last_reload_date = self.last_push = None
        self._hb_stop = threading.Event()
        self._hb_thread = self._server = self._thread = None
    def start(self):
        self._server, self._thread, self.base_url = start_server(make_handler(self._handle))
        self.port = self._server.server_address[1]
        if self.center_url:
            payload = {"server_host": "127.0.0.1", "server_port": self.port,
                       "server_type": self.role, "node_id": self.node_id}
            self._hb_thread = start_heartbeat(self.center_url, payload, self._hb_stop)
        return self
    def stop(self):
        self._hb_stop.set()
        self._hb_thread.join(timeout=2.0)
        stop_server(self._server, self._thread)
        self._server = self._thread = None
    def snapshot(self):
        return {"node_id": self.node_id, "role": self.role, "served_count": self.served_count,
                "quote_max_date": self.quote_max_date, "last_update_date": self.last_update_date,
                "last_reload_date": self.last_reload_date,
                "last_push": dict(self.last_push) if self.last_push else None,
                "update_daily_count": self.update_daily_count}
    def report_daily_done(self, center_url, date_str):
        self.last_update_date = date_str
        payload = {"server_port": self.port, "date": date_str, "node_id": self.node_id}
        return http_post(f"{center_url}/config_center/reload_barrier", payload)
    def metrics_text(self):
        return ("# HELP bepdemo_bes_served_total Total compute requests served by this node.\n"
                "# TYPE bepdemo_bes_served_total counter\n"
                f"bepdemo_bes_served_total {self.served_count}\n")
    def _handle(self, h, method):
        path, _, query = h.path.partition("?")
        body = h.read_body() if method == "POST" else b""
        if path.startswith(COMPUTE_PREFIXES):
            self.served_count += 1
            h.send_json(ok({"served_by": self.node_id, "path": path, "method": method}))
        elif method == "GET" and path == "/health":
            h.send_json(ok({"node_id": self.node_id}, "healthy"))
        elif method == "GET" and path == "/api/status":
            h.send_json(ok(self.snapshot()))
        elif method == "GET" and path == "/api/status/quote":
            h.send_json(ok({"quote_max_date": self.quote_max_date, "symbol_count": 5000}))
        elif method == "GET" and path == "/metrics":
            h.send_text(self.metrics_text())
        elif path == "/api/quote/update_daily":
            self.update_daily_count += 1
            self.last_update_date = self.quote_max_date = TRADE_DATE
            h.send_json(ok({"node_id": self.node_id, "quote_max_date": TRADE_DATE}))
        elif path == "/api/quote/reload":
            self.last_reload_date = self.quote_max_date = TRADE_DATE
            h.send_json(ok({"node_id": self.node_id, "full_reload": True}))
        elif path == "/api/push/parquet":
            self.last_push = {"kind": query_value(query, "kind"),
                              "date": query_value(query, "date"), "bytes": len(body),
                              "updated_at": h.headers.get("X-Updated-At", "")}
            h.send_json(ok({"node_id": self.node_id, "queued": True}))
        else:
            h.send_json(err(f"backend: not found {path}"), 404)
