"""mini_system.py — 05 全系统 mini 版：bes/cms、be_center、bep、模拟 nginx 入口。"""
import json
import threading
import time
import urllib.parse

from common import JsonHandler, ThreadedHTTPServer, http, http_get, http_post

PREV_QUOTE_DATE = "2026-12-18"  # 前一交易日：bes 初始行情水位
TRADE_DATE = "2026-12-21"       # 栅栏触发后推进到的交易日
COMPUTE_PREFIXES = ("/api/quant/backtest/", "/api/quant/backtest_param/", "/api/backtest/")
# ---------------------------------------------------------------- 公共工具
def ok(data, msg="success"):
    return {"status": 0, "msg": msg, "data": data}
def err(msg):
    return {"status": -1, "msg": msg, "data": {}}
def decode(resp):
    payload = resp.json() if resp.status is not None else None
    return payload if payload is not None else err(resp.error or f"HTTP {resp.status}")
def esc(value):
    return str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
def relabel(text, labels, seen):
    """给 Prometheus 样本注入 instance/server_type；HELP/TYPE 按 metric 名去重。"""
    extra = ",".join(f'{k}="{esc(v)}"' for k, v in labels.items())
    out = []
    for line in text.splitlines():
        if line.startswith("#"):
            parts = line.split(None, 3)
            if len(parts) >= 3 and parts[1] in ("HELP", "TYPE"):
                if (parts[1], parts[2]) in seen:
                    continue
                seen.add((parts[1], parts[2]))
            out.append(line)
        elif line:
            head, _, rest = line.partition(" ")
            out.append(f"{head}{{{extra}}} {rest}")
    return "\n".join(out)
def query_value(query, key):
    values = urllib.parse.parse_qs(query).get(key)
    return values[0] if values else ""
def start_server(handler_cls):
    server = ThreadedHTTPServer(("127.0.0.1", 0), handler_cls)
    thread = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_address[1]}"
def stop_server(server, thread):
    if server is not None:
        server.shutdown()
        server.server_close()
        if thread is not None:
            thread.join(timeout=2.0)
def make_handler(fn):
    """生成 GET/POST 分发处理器；PUT/PATCH/DELETE/OPTIONS 返回 405（HEAD 走标准库 501）。"""
    class Handler(JsonHandler):
        def do_GET(self):
            fn(self, "GET")
        def do_POST(self):
            fn(self, "POST")
        def do_PUT(self):
            self.send_json(err("method not allowed"), 405)
        do_PATCH = do_DELETE = do_OPTIONS = do_PUT
    return Handler
def start_heartbeat(center_url, payload, stop, interval=0.4):
    def loop():
        while not stop.is_set():
            http_post(f"{center_url}/api/register_server", payload, timeout=1.0)
            stop.wait(interval)
    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    return thread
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
