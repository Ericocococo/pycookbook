"""run_demo.py — 05 全系统 mini 版：一条命令跑通 8 个场景（顺序见各场景标题）。
对应 quant.core.frame：nginx.conf → StaticEntry；proxy.py → Gateway/RegistryCenter；
service.py、cache_update_service → BackendNode。用法："$PY" run_demo.py [--help]
"""
import argparse
import sys
import time

from common import force_utf8_stdio
from demo_context import Demo
from scenarios import s1_entry, s2_status, s3_metrics, s4_failover
from scenarios_control import s5_barrier, s6_push, s7_new_node, s8_center_down


def main(argv=None):
    force_utf8_stdio()
    args = argparse.ArgumentParser(description="05 全系统 mini 版：8 个场景一条命令跑通").parse_args(argv)
    print(f"[参数] {vars(args)}", flush=True)
    print("=" * 72)
    print("bep 网关架构学习 Demo · 05 全系统 mini 版（nginx → bep → bes，配套 be_center + cms）")
    print("=" * 72)
    demo = Demo()
    try:
        demo.start()
        demo.print_topology()
        for step in (s1_entry, s2_status, s3_metrics, s4_failover,
                     s5_barrier, s6_push, s7_new_node, s8_center_down):
            step(demo)
    finally:
        demo.cleanup()
    elapsed = time.monotonic() - demo.started
    failed = [msg for ok, msg in demo.checks if not ok]
    print(f"\n全部场景完成：总耗时 {elapsed:.2f}s；校验 {len(demo.checks)} 项，"
          f"通过 {len(demo.checks) - len(failed)} 项，失败 {len(failed)} 项")
    for msg in failed:
        print(f"  - 失败项：{msg}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
