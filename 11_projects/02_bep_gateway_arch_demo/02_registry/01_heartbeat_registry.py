"""02 注册中心：心跳注册、拉取发现与健康检查摘除（对应 be_center + bep 拉列表）。
Python 3.11+，仅用标准库；运行 $PY 01_heartbeat_registry.py（$PY 见同目录 README）。
演示：① 启动 registry + A + B：周期注册 + 拉列表缓存 + 缓存转发 compute；
  ② 停 B（不发注销）→ 心跳超时 + /health 探活失败 → 摘除；③ 启动 C → 自动发现；
  ④ 停 registry → consumer 保留 last-good 缓存继续转发，并打印【事实校正】。
对应真实项目（quant.core.frame）：CServerRegistExecuter（biz_util.py）、
RegisterServerHandler / QueryServerListHandler / CBackendServerManager（proxy.py）。
说明：节点用线程 + 127.0.0.1 临时端口模拟；demo 周期为心跳 1.0s、注册 0.4s、检查 0.2s、
拉取 0.3s（真实默认 10s / 5s / 3s）；④ 的 last-good 是教学改进，真实代码会清空本地列表。
"""

import argparse
import sys
import time

from discovery_consumer import DiscoveryConsumer
from registry_common import force_utf8_stdio, log, node_ids, wait_until
from registry_server import RegistryServer
from service_node import ServiceNode

# ---------------- 演示脚本：四个场景 + 事实校正 ----------------
def describe_compute(result: dict) -> str:
    if result["ok"]:
        body = result["body"]
        return f"served_by={body.get('served_by')} HTTP {result['code']}"
    return f"失败（HTTP {result['code']}）"

def run_demo() -> int:
    nodes = {}
    registry = consumer = None
    try:
        registry = RegistryServer()
        registry.start()
        for name in ("A", "B"):
            nodes[name] = ServiceNode(name)
            nodes[name].start(registry.url)
        consumer = DiscoveryConsumer(registry.url)
        consumer.start()
        wait_until(lambda: len(registry.list_servers()) == len(consumer.cached_ids()) == 2, 1.5)
        result = consumer.compute({"task": "condition_choose_stock", "seq": 1})
        log("场景①", f"registry={node_ids(registry.list_servers())} "
                     f"consumer={consumer.cached_ids()}；compute → {describe_compute(result)}")
        started = time.monotonic()
        nodes["B"].stop()
        wait_until(lambda: consumer.cached_ids() == [nodes["A"].node_id], 4.0)
        log("场景②", f"B 停止 {time.monotonic() - started:.2f}s 后 registry="
                     f"{node_ids(registry.list_servers())} consumer={consumer.cached_ids()}")
        started = time.monotonic()
        nodes["C"] = ServiceNode("C")
        nodes["C"].start(registry.url)
        expected = sorted([nodes["A"].node_id, nodes["C"].node_id])
        wait_until(lambda: sorted(consumer.cached_ids()) == expected, 1.5)
        log("场景③", f"C 启动 {time.monotonic() - started:.2f}s 后发现: {consumer.cached_ids()}")
        registry.stop()
        wait_until(lambda: consumer.last_pull_error != "", 1.5)
        log("场景④", f"拉取失败（{consumer.last_pull_error}）仍保留缓存: {consumer.cached_ids()}")
        results = [consumer.compute({"task": "condition_choose_stock", "seq": s}) for s in (1, 2)]
        for seq, item in enumerate(results, 1):
            log("场景④", f"compute #{seq} → {describe_compute(item)}")
        print(
            "\n【事实校正】真实 CBackendServerManager._update_servers_from_config_centers\n"
            "  汇总各 center 结果：全部不可达 / 非 200 / status != 0 / 返回空列表 → 并集为空 →\n"
            "  本地 server_map、backtest_servers 被清空；下一次拉取失败后 bep 返回 HTTP 503\n"
            "  （No available backend servers）。“be_center 不在请求热路径上”只在拉取成功且列表\n"
            "  非空时成立；本 demo 保留 last-good 是教学改进，自研需补重试、缓存与降级。"
        )
        print("结论：周期注册 + 拉列表缓存支撑动态发现；无注销靠心跳过期 + /health 摘除；"
              "有 K8s / Consul / Nacos / 云 LB 时不必自研。")
        return 0 if all(item["ok"] for item in results) else 1
    finally:
        if consumer is not None:
            consumer.stop()
        for node in nodes.values():
            node.stop()
        if registry is not None:
            registry.stop()
        log("清理", "所有逻辑节点、consumer、registry 已停止；线程与端口已释放")

def main() -> int:
    force_utf8_stdio()
    parser = argparse.ArgumentParser(description="演示注册中心：心跳注册、摘除、发现与缓存转发")
    args = parser.parse_args()
    print(f"[参数] {vars(args)}", flush=True)
    try:
        return run_demo()
    except KeyboardInterrupt:
        print("\n已中断")
        return 130

if __name__ == "__main__":
    sys.exit(main())
