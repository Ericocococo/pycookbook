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
import sys

from reload_common import force_utf8_stdio, http_json, section
from reload_components import BesNode, Center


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
    args = parser.parse_args()
    print(f"[参数] {vars(args)}", flush=True)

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
