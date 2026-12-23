"""广播、/api/status 状态聚合、/metrics 聚合与稳定 node_id（控制面统一视角）。

Python 3.11+，仅用标准库；运行方式与 --help 见同目录 README。
① GET /api/bes/status/quote：向全部 bes 广播，一次拿到 3 台行情水位。
② GET /api/status：聚合已注册非 proxy 节点（3 bes + 1 cms）的 info + detail。
③ GET /metrics：聚合 backtest + proxy，注入 instance=node_id、server_type，去重 HELP/TYPE，
   为每个目标合成 up；cms 不在聚合范围。
④ 容器重建换 IP：同 node_id 在新端口上线，instance 不变；另说明重叠窗口旧目标 up=0。
对应 quant.core.frame：core/server/proxy.py 的 `BesBroadcastProxy`、`BackendStatusProxy`、
`aggregate_metrics_text`、`relabel_prometheus_text`、`METRICS_SERVER_TYPES`；
`get_node_id` 在 qbase/common/util.py；/api/status、/api/bes/* 到 bep，/metrics 到 be_center，
抓取端配 `honor_labels: true`。
"""

import argparse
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


class ServiceNode:
    """模拟一台 bes（backtest）或 cms（cache_update）：健康、状态、指标接口。"""

    def __init__(self, node_id, role, max_date="2026-12-18", symbols=5200, total=0):
        self.node_id, self.role, self.server_type = node_id, role, role
        self.quote_max_date, self.symbol_count, self.total_requests = max_date, symbols, total
        self.http = HttpService(self.handle)
        self.url = self.http.url

    def handle(self, method, path, body):
        if path == "/health":
            return 200, {"status": 0, "msg": "healthy"}
        if path == "/metrics":
            return 200, self.metrics_text()
        if path not in ("/api/status", "/api/status/quote"):
            return 404, {"status": -1, "msg": "not found"}
        if self.role == "cache_update":
            data = {"service": "cache_mgr_service", "run_mode": "src",
                    "task_status": {"daily_all": "success"}}
            return 200, {"status": 0, "msg": "success", "data": data}
        data = {"quote_max_date": self.quote_max_date, "symbol_count": self.symbol_count,
                "is_loaded": True, "load_days": 30}
        payload = {"status": 0, "msg": "success", "data": data}
        if path == "/api/status":
            n = self.total_requests
            payload["stats"] = {"request_count": n, "request_failed_count": 0,
                                "request_success_count": n}
        return 200, payload

    def metrics_text(self):
        """返回 Prometheus 文本；bes 与 bep 有同名 request_*，用于演示 HELP/TYPE 去重。"""
        if self.role == "backtest":
            req = "/api/quant/backtest/condition_choose_stock"
            values = {"request_count": self.total_requests, "request_failed_count": 0,
                      "request_success_count": self.total_requests}
            lines = [x for name, val in values.items() for x in (
                f"# HELP {name} Total {name.replace('_', ' ')} of bes",
                f"# TYPE {name} counter", f'{name}{{request="{req}"}} {val}.0')]
            lines += ["# HELP quote_symbol_count Number of quote symbols loaded in memory",
                      "# TYPE quote_symbol_count gauge",
                      f"quote_symbol_count {self.symbol_count}.0"]
            return "\n".join(lines) + "\n"
        # 真实 cms 没有 /metrics；demo 挂一份，验证它不在白名单（request_count 与 bes 同名）
        return (
            "# HELP request_count Total request of cms\n"
            "# TYPE request_count counter\n"
            'request_count{request="/api/cache/status"} 4.0\n'
            "cms_task_runs_total 3.0\n"
        )


class ProxyHub:
    """模拟 bep/be_center 聚合面：一个入口，扇出抓取后汇总返回。"""

    def __init__(self, node_id="quant_bep.node-hq-1:8080"):
        self.node_id = node_id
        self.targets = {}  # server_url -> 注册信息
        self.http = HttpService(self.handle)
        self.url = self.http.url

    def register(self, node):
        self.targets[node.url] = {"server_url": node.url, "node_id": node.node_id,
                                  "server_type": node.server_type,
                                  "cur_req_count": 0, "request_load_capacity": 100}

    def handle(self, method, path, body):
        if path == "/health":
            return 200, {"status": 0, "msg": "healthy"}
        if path == "/api/status":
            return 200, self.aggregate_status()
        if path == "/metrics":
            return 200, self.aggregate_metrics_text()
        if path.startswith("/api/bes/"):
            return 200, self.broadcast(path[len("/api/bes/"):])
        return 404, {"status": -1, "msg": "not found"}

    def broadcast(self, sub):
        """对应 BesBroadcastProxy：向全部 backtest 转发 /api/<sub>。"""
        data = {}
        for t in self.targets.values():
            if t["server_type"] == "backtest":
                code, raw = http_get(t["server_url"] + "/api/" + sub, timeout=10)
                data[t["server_url"]] = (json.loads(raw) if code == 200 else
                                         {"status": -1, "msg": f"HTTP {code}"})
        return {"status": 0, "msg": "success", "data": data, "stats": ZERO_STATS}

    def aggregate_status(self):
        """对应 BackendStatusProxy：已注册非 proxy 节点返回 info + detail。"""
        data = {}
        for t in self.targets.values():
            if t["server_type"] == "proxy":
                continue
            info = {k: t[k] for k in ("server_type", "cur_req_count",
                                      "request_load_capacity", "node_id")}
            code, detail = http_json(t["server_url"] + "/api/status", timeout=3)
            if code != 200:
                detail = {"status": -1, "msg": detail.get("msg", f"HTTP {code}")}
            data[t["server_url"]] = {"info": info, "detail": detail}
        return {"status": 0, "msg": "success", "data": data, "stats": ZERO_STATS}

    def aggregate_metrics_text(self):
        """对应 aggregate_metrics_text：只聚合 backtest + proxy，注入标签并合成 up。"""
        seen, ups = set(), []
        blocks = ["# HELP up 1 if the instance metrics endpoint is reachable, 0 otherwise.",
                  "# TYPE up gauge"]
        targets = [t for t in self.targets.values()
                   if t["server_type"] in METRICS_SERVER_TYPES]
        targets.append({"server_url": "", "node_id": self.node_id, "server_type": "proxy"})
        for t in targets:
            if t["server_type"] == "proxy":
                ok = True
                # bep 自身指标：request_* 只统计受限核心回测转发，demo 未模拟，保持 0
                text = "".join(f"# HELP {n} Total {n.replace('_', ' ')} of bep\n"
                               f"# TYPE {n} counter\n"
                               f'{n}{{request="proxy_forward"}} 0.0\n'
                               for n in ("request_count", "request_failed_count",
                                         "request_success_count"))
            else:
                code, raw = http_get(t["server_url"] + "/metrics", timeout=5)
                ok, text = code == 200, raw.decode("utf-8", errors="replace")
            labels = {"instance": t["node_id"], "server_type": t["server_type"]}
            if ok and text:
                blocks.append(relabel_prometheus_text(text, labels, seen))
            ups.append(f'up{{instance="{t["node_id"]}",server_type="{t["server_type"]}"}} '
                       f"{int(ok)}")
        return "\n".join(blocks + ups) + "\n"


def main():
    force_utf8_stdio()
    parser = argparse.ArgumentParser(description="演示广播、状态聚合、/metrics 聚合与稳定 node_id")
    parser.parse_args()

    nodes, hub = [], ProxyHub()
    try:
        nodes = [
            ServiceNode("quant_bes.node-hq-1:8081", "backtest", total=12),
            ServiceNode("quant_bes.node-hq-2:8081", "backtest", total=9),
            ServiceNode("quant_bes.node-broker-1:8081", "backtest",
                        "2026-12-17", 5192, 7),
            ServiceNode("quant_cms.node-hq-1:8070", "cache_update", total=4),
        ]
        for node in nodes:
            hub.register(node)
        print(f"节点身份（node_id 固定）: {[(n.server_type, n.node_id) for n in nodes]}")
        print(f"ProxyHub（模拟 bep/be_center）监听 {hub.url}，proxy 节点 {hub.node_id}")
        print("成员边界: /api/status=bes+cms（非 proxy）；/api/bes/*=bes；/metrics=bes+proxy")

        section("① /api/bes/status/quote：向全部 bes 广播，一次拿到 3 台行情水位")
        by_url = {n.url: n for n in nodes}
        code, body = http_json(hub.url + "/api/bes/status/quote", timeout=15)
        print(f"GET {hub.url}/api/bes/status/quote -> HTTP {code}；"
              f"data 共 {len(body.get('data', {}))} 台")
        for url, resp in body.get("data", {}).items():
            d = resp["data"]
            print(f"  {by_url[url].node_id:<32} quote_max_date={d['quote_max_date']} "
                  f"symbol_count={d['symbol_count']} is_loaded={d['is_loaded']}")
        print("  结论①: 一个入口看全 3 台水位，broker-1 落后一天；stats 保持 0（广播不计入）")

        section("② /api/status：聚合已注册非 proxy 节点（demo：3 bes + 1 cms）的 info + detail")
        code, body = http_json(hub.url + "/api/status", timeout=15)
        print(f"GET {hub.url}/api/status -> HTTP {code}；"
              f"data 共 {len(body.get('data', {}))} 个节点")
        for item in body.get("data", {}).values():
            info = item["info"]
            print(f"  [{info['server_type']:<12}] {info['node_id']:<32} "
                  f"cur={info['cur_req_count']}/{info['request_load_capacity']} "
                  f"detail={item['detail']['data']}")
        print("  结论②: info 来自注册信息、detail 是节点响应；不含 proxy；stats 保持 0")

        section("③ /metrics：聚合 bes + bep（instance=node_id、HELP/TYPE 去重、合成 up）")
        code, raw = http_get(hub.url + "/metrics", timeout=10)
        lines = raw.decode("utf-8", errors="replace").splitlines()
        print(f"GET {hub.url}/metrics -> HTTP {code}（{len(lines)} 行）")
        print("  HELP 各一次:", [ln.split()[2] for ln in lines if ln.startswith("# HELP ")])
        print("  TYPE 各一次:", [ln.split()[2] for ln in lines if ln.startswith("# TYPE ")])
        print("\n".join("  " + ln for ln in lines
                        if ln.startswith(("request_count{", "quote_symbol_count{", "up{"))))
        print("  结论③: 同名 metric 的 HELP/TYPE 只留一份；instance 用 node_id；cms 不在白名单")

        section("④ 容器重建换 IP：停掉 bes-hq-1，在新端口用同一 node_id 启动替代实例")
        old = nodes[0]
        old.http.stop()
        hub.targets.pop(old.url)  # 模拟健康检查摘除旧 URL
        new = ServiceNode(old.node_id, "backtest", symbols=5203, total=1)
        nodes[0] = new
        hub.register(new)
        print(f"  重建: {old.node_id} {old.url} -> {new.url}（node_id 不变）")
        code, raw = http_get(hub.url + "/metrics", timeout=10)
        lines = raw.decode("utf-8", errors="replace").splitlines()
        print(f"  GET {hub.url}/metrics -> HTTP {code}，up 行：")
        print("\n".join("    " + ln for ln in lines if ln.startswith("up{")))
        print("  hq-1 样本:", next(ln for ln in lines
                                   if ln.startswith("quote_symbol_count{") and old.node_id in ln))
        print("  结论④: instance 用稳定 node_id 不变；重叠窗口旧目标 up=0 会导致重复 series")
    finally:
        hub.http.stop()
        for n in nodes:
            n.http.stop()
        print("\n已清理：hub 与全部节点（含重建后的新实例）的本地 HTTP 服务已关闭")
    return 0


if __name__ == "__main__":
    sys.exit(main())
