"""05_full_system 内部模块：公共常量与工具（响应包装、Prometheus 重打标、HTTP 启停与心跳）。"""
import threading
import urllib.parse

from common import JsonHandler, ThreadedHTTPServer, http_post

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
