"""04_control_plane 广播与指标 demo 内部模块：HTTP 客户端、Prometheus 重打标、分节打印与 HTTP 服务。"""

import json
import re
import sys
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
# Prometheus 样本行: name{labels} value [timestamp]，与真实 proxy.py 同一正则
_PROM_SAMPLE_RE = re.compile(r"^([a-zA-Z_:][a-zA-Z0-9_:]*)(\{.*\})?(\s+.+)$")
# 与真实 CBackendServerManager.METRICS_SERVER_TYPES 一致: 只聚合 bes + bep
METRICS_SERVER_TYPES = ("backtest", "proxy")
ZERO_STATS = {"request_count": 0, "request_failed_count": 0, "request_success_count": 0}


def force_utf8_stdio():
    """Windows 下 stdout/stderr 重定向时默认本地编码（如 GBK），统一切到 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)


def http_get(url, timeout=5.0):
    """发 GET 请求（绕开系统代理），返回 (状态码, bytes)；失败返回 (0, 错误信息)。"""
    try:
        with _OPENER.open(url, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return 0, str(e).encode("utf-8", errors="replace")


def http_json(url, timeout=5.0):
    """发 GET 请求并解析 JSON；失败返回 (0, {"status": -1, ...})。"""
    code, raw = http_get(url, timeout)
    try:
        return code, json.loads(raw) if code and raw else {}
    except (ValueError, UnicodeDecodeError):
        return code, {"status": -1, "msg": raw.decode("utf-8", errors="replace")[:200]}


def relabel_prometheus_text(text, extra_labels, seen_meta):
    """给样本注入 instance/server_type；HELP/TYPE 按 (种类, metric 名) 跨实例去重。"""
    labels = ",".join(f'{k}="{v}"' for k, v in extra_labels.items())
    out = []
    for line in text.splitlines():
        if line.startswith(("# HELP ", "# TYPE ")):
            key = tuple(line.split(None, 3)[1:3])
            if key not in seen_meta:
                seen_meta.add(key)
                out.append(line)
        elif m := _PROM_SAMPLE_RE.match(line):
            name, old, rest = m.groups()
            inner = old[1:-1].strip() if old else ""
            out.append(f"{name}{{{inner + ',' if inner else ''}{labels}}}{rest}")
    return "\n".join(out)


def section(title):
    print(f"\n{'=' * 72}\n{title}\n{'=' * 72}")


class HttpService:
    """线程内 HTTP 服务（GET）：127.0.0.1 随机端口，dispatch 返回 (code, dict|str)。"""

    def __init__(self, dispatch):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                return

            def do_GET(self):
                code, obj = dispatch("GET", self.path.split("?")[0], {})
                raw = (json.dumps(obj, ensure_ascii=False) if isinstance(obj, dict)
                       else obj).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(
            target=self._server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        )
        self._thread.start()
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"

    def stop(self):
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=3)
