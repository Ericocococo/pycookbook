"""04_control_plane 广播与指标 demo 内部模块：模拟入口聚合面（ProxyHub）的广播、状态与 /metrics 聚合。"""

import json

from metrics_common import (
    METRICS_SERVER_TYPES,
    ZERO_STATS,
    HttpService,
    http_get,
    http_json,
    relabel_prometheus_text,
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
