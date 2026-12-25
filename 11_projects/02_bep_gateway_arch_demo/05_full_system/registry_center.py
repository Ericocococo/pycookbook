"""05_full_system 内部模块：逻辑 be_center（RegistryCenter）：注册发现、健康检查、栅栏与推送扇出。"""
import json
import threading
import time

from common import http, http_get, http_post
from system_utils import (
    decode,
    err,
    esc,
    make_handler,
    ok,
    query_value,
    relabel,
    start_server,
    stop_server,
)

# ---------------------------------------------------------------- be_center
class RegistryCenter:
    """逻辑 be_center：注册发现、健康检查、reload 栅栏、T0 推送扇出、metrics 聚合。"""
    def __init__(self):
        self.nodes = {}
        self.barrier_date, self.reported, self.barrier_triggered = None, set(), False
        self._stop, self._health_thread = threading.Event(), None
    def start(self):
        self._server, self._thread, self.base_url = start_server(make_handler(self._handle))
        self._health_thread = threading.Thread(target=self._health_loop, daemon=True)
        self._health_thread.start()
        return self
    def stop(self):
        self._stop.set()
        self._health_thread.join(timeout=2.0)
        stop_server(self._server, self._thread)
        self._server = self._thread = None
    def servers(self, server_type=None):
        return [dict(v) for v in list(self.nodes.values())
                if server_type is None or v["server_type"] == server_type]
    def register(self, url, server_type, node_id=None):
        rec = self.nodes.setdefault(url, {"server_url": url, "server_type": server_type,
                                          "node_id": str(node_id) if node_id else url})
        rec["active_time"] = time.time()
        if node_id:
            rec["node_id"] = str(node_id)
    def _health_loop(self):
        while not self._stop.is_set():
            for s in self.servers():
                if time.time() - s["active_time"] >= 1.0:
                    if http_get(f"{s['server_url']}/health", timeout=0.5).status == 200:
                        self.register(s["server_url"], s["server_type"], s["node_id"])
                    else:
                        self.nodes.pop(s["server_url"], None)
            self._stop.wait(0.25)
    def report_reload_done(self, reporter, date_str):
        live = sorted({s["node_id"] for s in self.servers("cache_update")})
        if date_str != self.barrier_date:
            self.barrier_date, self.reported, self.barrier_triggered = date_str, set(), False
        self.reported.add(reporter)
        pending = sorted(set(live) - self.reported)
        trigger = not self.barrier_triggered and bool(live) and not pending
        self.barrier_triggered |= trigger
        return trigger, pending
    def _fanout_update_daily(self):
        for s in self.servers("backtest"):
            http_post(f"{s['server_url']}/api/quote/update_daily", {"days": 1})
    def push_index(self, kind, date_str, updated_at, body):
        results = {}
        for s in self.servers("backtest"):
            url = f"{s['server_url']}/api/push/parquet?kind={kind}&date={date_str}"
            headers = {"Content-Type": "application/octet-stream", "X-Updated-At": updated_at}
            results[s["server_url"]] = decode(http("POST", url, body, headers, timeout=3.0))
        return results
    def aggregate_metrics_text(self):
        seen = set()
        blocks = ["# HELP up 1 if the instance metrics endpoint is reachable, 0 otherwise.",
                  "# TYPE up gauge"]
        for s in self.servers("backtest") + self.servers("proxy"):
            labels = {"instance": s["node_id"], "server_type": s["server_type"]}
            resp = http_get(f"{s['server_url']}/metrics", timeout=1.5)
            if resp.status == 200 and resp.body:
                blocks.append(relabel(resp.body.decode("utf-8", errors="replace"), labels, seen))
            pair = ",".join(f'{k}="{esc(v)}"' for k, v in labels.items())
            blocks.append(f"up{{{pair}}} {int(resp.status == 200)}")
        return "\n".join(blocks) + "\n"
    def _handle(self, h, method):
        path, _, query = h.path.partition("?")
        if method == "GET":
            if path == "/api/server/query_server_list":
                servers = self.servers()
                h.send_json(ok({"servers": servers, "total_count": len(servers)}))
            elif path == "/metrics":
                h.send_text(self.aggregate_metrics_text())
            else:
                h.send_json(err(f"center: not found {path}"), 404)
            return
        body = h.read_body()
        if path == "/api/register_server":
            data = json.loads(body) if body else {}
            url = (f"{data.get('server_protocol', 'http')}://{data.get('server_host', '127.0.0.1')}"
                   f":{data['server_port']}")
            self.register(url, data.get("server_type", "backtest"), data.get("node_id"))
            h.send_json(ok({"server_url": url}))
        elif path == "/config_center/reload_barrier":
            data = json.loads(body) if body else {}
            reporter = str(data.get("node_id") or h.client_address[0])
            trigger, pending = self.report_reload_done(reporter, data["date"])
            if trigger:
                self._fanout_update_daily()
            h.send_json(ok({"triggered": trigger, "pending": pending}))
        elif path == "/api/push_index":
            passed = h.headers.get("X-Updated-At", "")
            results = self.push_index(query_value(query, "kind"), query_value(query, "date"),
                                      passed, body)
            h.send_json(ok(results))
        else:
            h.send_json(err(f"center: not found {path}"), 404)
