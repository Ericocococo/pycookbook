"""04_control_plane reload 栅栏 demo 内部模块：模拟 bes（BesNode）与 be_center（Center）。"""

from reload_common import HttpService, http_json


class BesNode:
    """模拟一台 bes：只保留 update_daily、reload，按本地 clock_date 记录日期。"""

    def __init__(self, node_id, label, clock_date):
        self.node_id, self.label, self.clock_date = node_id, label, clock_date
        self.last_update_date = self.last_full_reload_date = None
        self.update_dates, self.reload_dates = [], []
        self.http = HttpService(f"bes-{label}", self.handle)
        self.url = self.http.url

    def handle(self, method, path, body):
        if method == "POST" and path == "/api/quote/update_daily":
            days = int(body.get("days", 1))
            self.last_update_date = self.clock_date
            self.update_dates.append(self.clock_date)
            print(f"    [{self.label}] update_daily(days={days}) -> "
                  f"last_update_date={self.last_update_date}")
            return 200, {"status": 0, "msg": "success", "data": {"days": days}}
        if method == "POST" and path == "/api/quote/reload":
            self.last_full_reload_date = self.clock_date
            self.reload_dates.append(self.clock_date)
            print(f"    [{self.label}] reload -> last_full_reload_date="
                  f"{self.last_full_reload_date}")
            return 200, {"status": 0, "msg": "success", "data": {}}
        return 404, {"status": -1, "msg": "not found"}

    def line(self, date_str):
        upd, full = self.update_dates.count(date_str), self.reload_dates.count(date_str)
        return (f"  [{self.label}] last_update_date={self.last_update_date} "
                f"last_full_reload_date={self.last_full_reload_date} | "
                f"{date_str}: update_daily x{upd}, reload x{full}")


class Center:
    """模拟一个 be_center 进程：注册表 + 每日栅栏状态 + 04:00 兜底全量 reload。"""

    def __init__(self, name):
        self.name = name
        self.registry = {}  # server_url -> {server_url, server_type, node_id}
        self.barrier_date, self.reported = "", set()
        self.triggered = False
        self.http = HttpService(f"center-{name}", self.handle)
        self.url = self.http.url

    def add(self, url, server_type, node_id):
        self.registry[url] = {"server_url": url, "server_type": server_type, "node_id": node_id}

    def backtest_nodes(self):
        return [s for s in self.registry.values() if s["server_type"] == "backtest"]

    def live_cms_ids(self):
        return sorted({s["node_id"] for s in self.registry.values()
                       if s["server_type"] == "cache_update"})

    def handle(self, method, path, body):
        if method != "POST" or path != "/config_center/reload_barrier":
            return 404, {"status": -1, "msg": "not found"}
        date_str = str(body.get("date", ""))
        reporter = str(body.get("node_id", ""))
        trigger, pending = self.report_reload_done(reporter, date_str)
        print(f"    [{self.name}] 收到上报 date={date_str} 来自={reporter} | "
              f"live={self.live_cms_ids()} pending={pending}")
        if trigger:
            print(f"    [{self.name}] 栅栏集齐（{len(self.live_cms_ids())} 台 cms）-> "
                  f"向 {len(self.backtest_nodes())} 台 bes 下发 update_daily(days=1)")
            self.fanout_daily()
        else:
            print(f"    [{self.name}] 不触发（{'已触发' if self.triggered else '未集齐'}）")
        return 200, {"status": 0, "msg": "success",
                     "data": {"triggered": trigger, "pending": pending}}

    def report_reload_done(self, reporter, date_str):
        """栅栏核心：跨天重置；集齐全部 live cms 且当天未触发时才触发一次。"""
        live = self.live_cms_ids()
        if date_str != self.barrier_date:
            self.barrier_date, self.reported, self.triggered = date_str, set(), False
        self.reported.add(reporter)
        pending = sorted(set(live) - self.reported)
        trigger = not self.triggered and bool(live) and not pending
        if trigger:
            self.triggered = True
        return trigger, pending

    def _post_bes(self, path, payload=None):
        for rec in self.backtest_nodes():
            http_json("POST", rec["server_url"] + path, payload)

    def fanout_daily(self):
        """对应 reload_proxy_server(mode="daily", days=1)：向全部 bes 发 update_daily。"""
        self._post_bes("/api/quote/update_daily", {"days": 1})

    def fallback_full_reload(self):
        """对应 CDailyReloadTaskScheduler.execute：不看栅栏，无条件全量 reload。"""
        print(f"    [{self.name}] 04:00 兜底: 无条件向 {len(self.backtest_nodes())} 台 bes "
              "下发 /api/quote/reload")
        self._post_bes("/api/quote/reload")
