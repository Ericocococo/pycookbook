"""04_control_plane 广播与指标 demo 内部模块：模拟节点（ServiceNode）与服务 / 指标接口。"""

from metrics_common import HttpService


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
