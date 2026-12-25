"""网关故障转移与重试预算：只对 504 换节点重试，并用令牌桶压制重试风暴。

Python 3.11+，仅用标准库：
    "$PY" 02_failover_retry_budget.py          # 直接运行演示
    "$PY" 02_failover_retry_budget.py --help   # 查看说明

演示（3 个 backtest 节点 B1/B2/B3 是线程内 HTTP 服务，网关 MiniBep 是进程内转发器）：
  ① 慢节点超时 / 节点断连 → 504 → 换节点重试成功；tried 排除已试节点
  ② 业务错误（HTTP 200 + status=-1）与后端 HTTP 500 原样透传，不重试
  ③ B2/B3 失效、B1 正常，连续 40 个请求：令牌桶把重试从无预算的 78 次压到 23 次
  ④ B2/B3 恢复，20 个成功请求把预算从 0.90 回补到 2.90（每次响应 +0.1）

对应 core/server/proxy.py：max_retries=3 含首次（max_attempts=min(3, 注册数)），
只对 status_code == 504 重试；令牌桶（真实 100.0/0.1）每次重试扣 1、最终响应回填 0.1。
教学简化：request_timeout=0.3s（真实 30s）；dead 节点收请求直接断连、不自动摘除。
"""

import argparse
import sys

from failover_common import BUDGET_MAX, MAX_RETRIES, TIMEOUT, TOKEN_RATIO, force_utf8_stdio
from failover_components import BackendNode, MiniBep
from failover_scenarios import demo_failover, demo_no_retry, demo_recovery, demo_retry_storm


def run_demo() -> int:
    nodes: dict[str, BackendNode] = {}
    try:
        nodes = {name: BackendNode(name) for name in ("B1", "B2", "B3")}
        bep = MiniBep(list(nodes.values()))
        print("03_gateway / 02 故障转移与重试预算：只重试 504 + 换节点 + 令牌桶压制放大")
        print(f"注册节点数={len(bep.servers)}，max_retries={MAX_RETRIES}，"
              f"request_timeout={TIMEOUT}s，令牌桶={BUDGET_MAX}/{TOKEN_RATIO}（真实 100.0/0.1）")
        for demo in (demo_failover, demo_no_retry, demo_retry_storm, demo_recovery):
            demo(nodes, bep)
        print("\n总结：只对 504 换节点重试；max_retries=3 含首次；扣令牌防放大，响应回填 0.1。")
        return 0
    finally:
        for node in nodes.values():
            node.stop()
        print("已清理：3 个节点服务均已停止（daemon 线程随进程退出）。")


def main() -> int:
    force_utf8_stdio()
    args = argparse.ArgumentParser(description="演示网关故障转移、504 重试与令牌桶预算").parse_args()
    print(f"[参数] {vars(args)}", flush=True)
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
