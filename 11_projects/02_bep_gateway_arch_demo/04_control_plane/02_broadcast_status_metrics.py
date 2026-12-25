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
import sys

from metrics_common import force_utf8_stdio, http_get, http_json, section
from metrics_hub import ProxyHub
from metrics_nodes import ServiceNode


def main():
    force_utf8_stdio()
    parser = argparse.ArgumentParser(description="演示广播、状态聚合、/metrics 聚合与稳定 node_id")
    args = parser.parse_args()
    print(f"[参数] {vars(args)}", flush=True)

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
