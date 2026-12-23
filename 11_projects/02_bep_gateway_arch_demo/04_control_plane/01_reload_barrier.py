"""夜间 reload 栅栏 + 04:00 兜底全量 reload（控制面核心机制）。

Python 3.11+，仅用标准库；运行方式与 --help 见同目录 README。
① 单中心：2 cms + 3 bes，全部存活 cms 上报后才触发一次 update_daily，重复上报不触发；
   cms 下线摘除后 live 名单缩小，剩余 cms 上报即集齐。
② 多中心：VIP 分流各自 pending、永不触发；tasks. 逐 IP 上报各自触发，bes 收到 2 次。
③ 04:00 兜底：不看栅栏状态无条件全量 reload；每个 center 各跑一遍。
要点：栅栏状态在 be_center 进程内存里，多实例不共享；逐 IP 上报能集齐但会重复扇出。
对应 quant.core.frame：bin/cache_mgr_service.py `_report_reload_barrier`；
core/server/proxy.py `CReloadBarrier`、`CDailyReloadTaskScheduler`、`reload_proxy_server`。
说明：真实服务是 Tornado 异步扇出；demo 用线程内 HTTP + 标准库 urllib 同步调用。
"""

import argparse
import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def force_utf8_stdio():
    """Windows 下 stdout/stderr 重定向时默认本地编码（如 GBK），统一切到 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)


def http_json(method, url, payload=None, timeout=10.0):
    """发 JSON 请求（绕开系统代理），返回 (状态码, dict)；失败返回 (0, {"status": -1})。"""
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with _OPENER.open(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        return e.code, {"status": -1, "msg": f"HTTP {e.code}"}
    except Exception as e:  # URLError / 超时 / JSON 解析失败
        return 0, {"status": -1, "msg": str(e)}


def section(title):
    print(f"\n{'=' * 72}\n{title}\n{'=' * 72}")


class HttpService:
    """线程内 HTTP 服务：127.0.0.1 随机端口，dispatch(method, path, body) -> (code, obj)。"""

    def __init__(self, name, dispatch):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                return

            def _reply(self):
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
                code, obj = dispatch(self.command, self.path.split("?")[0], body)
                raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            do_GET = do_POST = _reply

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(
            target=self._server.serve_forever, kwargs={"poll_interval": 0.05},
            daemon=True, name=name,
        )
        self._thread.start()
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"

    def stop(self):
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=3)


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


def report_barrier(center, node_id, date_str, label):
    """模拟 cms 向一个 be_center 上报；对应 _report_reload_barrier 的单次 POST。"""
    payload = {"server_port": 8070, "date": date_str, "node_id": node_id}
    code, body = http_json("POST", center.url + "/config_center/reload_barrier", payload)
    data = body.get("data", {})
    print(f"  [{label}] -> {center.name}: HTTP {code} triggered={data.get('triggered')} "
          f"pending={data.get('pending')}")


def print_bes_state(bes_nodes, date_str):
    for b in bes_nodes:
        print(b.line(date_str))


def main():
    force_utf8_stdio()
    parser = argparse.ArgumentParser(description="演示夜间 reload 栅栏、多中心上报与 04:00 兜底")
    parser.parse_args()

    date1, date2, date3, date4 = "2026-12-18", "2026-12-19", "2026-12-21", "2026-12-22"
    bes_nodes, centers = [], []
    try:
        bes_nodes = [BesNode(f"quant_bes.node-hq-{i}:8081", f"bes-hq-{i}", date1)
                     for i in (1, 2, 3)]
        cms_urls = {"quant_cms.node-hq-1:8070": "http://10.0.0.11:8070",
                    "quant_cms.node-hq-2:8070": "http://10.0.0.12:8070"}
        cms1, cms2 = cms_urls
        c1 = Center("C1")
        centers.append(c1)
        for b in bes_nodes:
            c1.add(b.url, "backtest", b.node_id)
        for cms_id, url in cms_urls.items():
            c1.add(url, "cache_update", cms_id)
        print(f"节点身份（node_id 固定，换 IP 不变）: bes={[b.node_id for b in bes_nodes]}")
        print(f"  cms={list(cms_urls)}（占位地址，不发请求）；be_center C1 监听 {c1.url}")

        section(f"① 单中心：全部存活 cms 上报后才触发（date={date1}）")
        report_barrier(c1, cms1, date1, "cms-hq-1")
        report_barrier(c1, cms2, date1, "cms-hq-2")
        print_bes_state(bes_nodes, date1)
        report_barrier(c1, cms1, date1, "cms-hq-1")
        print("  结论①: 2 台 cms 都上报后只触发一次；重复上报（triggered=False）不重复下发")

        section(f"① 补充：cms 下线摘除后 live 缩小，剩余 cms 上报即集齐（date={date2}）")
        for b in bes_nodes:
            b.clock_date = date2
        c1.registry.pop(cms_urls[cms2])
        report_barrier(c1, cms1, date2, "cms-hq-1")
        print_bes_state(bes_nodes, date2)
        c1.add(cms_urls[cms2], "cache_update", cms2)

        section("② 多中心：VIP 随机分流 -> 各自 pending；tasks. 逐 IP 上报 -> 各自集齐")
        c2 = Center("C2")
        centers.append(c2)
        for b in bes_nodes:
            b.clock_date = date3
            c2.add(b.url, "backtest", b.node_id)
        for cms_id, url in cms_urls.items():
            c2.add(url, "cache_update", cms_id)
        print("  路径 A（VIP）: 每次上报只落到 C1 或 C2 一台")
        for cms_id, label, picked in (
            (cms1, "cms-hq-1", c1), (cms2, "cms-hq-2", c2)
        ):
            print(f"    {label} 上报 -> {picked.name}")
            report_barrier(picked, cms_id, date3, label)
        print(f"  bes 在 {date3} 的 update_daily 次数："
              f"{[b.update_dates.count(date3) for b in bes_nodes]}（两边都缺一台，不触发）")
        print("  路径 B（tasks. 逐 IP）:")
        for cms_id, label in ((cms1, "cms-hq-1"), (cms2, "cms-hq-2")):
            for center in (c1, c2):
                report_barrier(center, cms_id, date3, label)
        print(f"  bes 在 {date3} 的 update_daily 次数："
              f"{[b.update_dates.count(date3) for b in bes_nodes]}（C1/C2 各触发一次 -> 重复扇出）")
        print("  结论②: 状态各自在内存，VIP 永远集不齐；逐 IP 能集齐但会重复扇出")

        section(f"③ 04:00 兜底：不看栅栏状态，每个 center 各跑一遍（date={date4}）")
        for b in bes_nodes:
            b.clock_date = date4
        report_barrier(c1, cms1, date4, "cms-hq-1")
        c1.fallback_full_reload()
        c2.fallback_full_reload()
        print_bes_state(bes_nodes, date4)
        print(f"  bes 在 {date4} 的全量 reload 次数："
              f"{[b.reload_dates.count(date4) for b in bes_nodes]}（多实例各自兜底 -> 重复下发）")
        print("  结论③: 兜底无条件执行；多实例会各下发一轮")
    finally:
        for x in centers + bes_nodes:
            x.http.stop()
        print("\n已清理：bes 与 center 的本地 HTTP 服务全部关闭")
    return 0


if __name__ == "__main__":
    sys.exit(main())
