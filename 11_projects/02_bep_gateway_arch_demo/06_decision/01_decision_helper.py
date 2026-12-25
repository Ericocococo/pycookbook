#!/usr/bin/env python3
"""bep 决策助手：什么时候需要自研网关/注册中心/控制面？

运行（在 06_decision/ 目录下；$PY 为任意 Python 3.11+ 可执行文件，本机 quant311 见 README）：
    "$PY" 01_decision_helper.py                     # 评估全部 10 个场景
    "$PY" 01_decision_helper.py --list              # 列出场景编号与名称
    "$PY" 01_decision_helper.py --scenario 7        # 只评估场景 7
    "$PY" 01_decision_helper.py --scenario "quant.core.frame 现状"

演示什么：
  把 01~05 学到的机制（注册中心、网关、控制面）变成可复用的“决策尺子”：按部署规模与
  需求维度判断是否需要自研 bep / be_center。判定输入是部署形态 + 需求维度，不是 Web 框架；
  注册中心、通用转发、业务感知网关、控制面、监控聚合拆开看，平台已覆盖时优先用现成。

注意：
  - 规则是经验阈值，不是硬性标准；平台已覆盖时不要重复造。
  - 规则实现与 00_design/20261221_02_需要bep吗_决策指南.md 一致，改规则要两边同步。
  - 单进程、单机多 worker（无任何高级需求时）、多机静态 upstream、TLS/静态/登录/限流
    都不是自研 bep 的理由。
  - 内置 10 个场景覆盖规则 1、2、3a、3d、4、5；规则 3b（只自研、无控制面）、
    3c（用现成网关/服务发现，控制面另做）与 platform_gateway=True 改变结论的情形未被内置场景覆盖，
    可手工构造场景 dict 调用 evaluate()。
  - 输出中的外部组件与配置为通用示例，未在本机实测；每次运行末尾会打印同样提示。
"""

import argparse
import sys

from decision_output import (
    _print_unverified_footer,
    print_scenario_detail,
    print_summary_table,
    resolve_scenario,
)
from decision_rules import evaluate
from decision_scenarios import CONCLUSIONS, SCALE_LABELS, SCENARIOS


def force_utf8_stdio() -> None:
    """Windows 下 stdout 被重定向到管道/文件时默认用本地编码（如 GBK），统一改为 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass


def main(argv: list[str] | None = None) -> int:
    """命令行入口：默认全跑，--list 列场景，--scenario 只评估一个。"""
    force_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="bep 决策助手：按 10 个内置场景判断什么时候需要自研网关/注册中心/控制面",
        epilog=(
            "先设 PY（任意 Python 3.11+ 可执行文件，本机 quant311 见 README），再执行：\n"
            '  "$PY" 01_decision_helper.py [--list | --scenario NAME]'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--list", action="store_true", help="列出全部内置场景编号与名称")
    group.add_argument(
        "--scenario", metavar="NAME", help="只评估一个场景：编号、完整中文名或唯一子串"
    )
    args = parser.parse_args(argv)
    print(f"[参数] {vars(args)}", flush=True)

    if args.list:
        print(f"内置场景（共 {len(SCENARIOS)} 个）：")
        for idx, s in enumerate(SCENARIOS, 1):
            print(f"  {idx:>2}. {s['name']}  [{s['scale']}：{SCALE_LABELS[s['scale']]}]")
        _print_unverified_footer()
        return 0

    if args.scenario is not None:
        scenario, error = resolve_scenario(args.scenario)
        if scenario is None:
            parser.error(error or "未找到场景")
        print("① 单场景评估\n")
        print_scenario_detail(scenario, evaluate(scenario), SCENARIOS.index(scenario) + 1)
        _print_unverified_footer()
        return 0

    results = [(scenario, evaluate(scenario)) for scenario in SCENARIOS]
    print("① 逐场景评估\n")
    for idx, (scenario, result) in enumerate(results, 1):
        print_scenario_detail(scenario, result, idx)
    print("② 决策速查表\n")
    print_summary_table(results)
    print("\n③ 结论回顾\n" + "\n".join(f"  {i}. {line}" for i, line in enumerate(CONCLUSIONS, 1)))
    _print_unverified_footer()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
