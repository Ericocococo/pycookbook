"""④⑤ pstats 过滤与调用关系：只看特定函数 / 追调用链。

Python 3.12 | 标准库 | 可单独运行：python stats_filtering.py
示例工作负载定义在入口 01_cprofile.py，报表里的 filename:lineno 与入口一致。
"""
import cProfile
import importlib
import pstats


# 导入口 01_cprofile.py 里的被分析函数（模块名以数字开头，用 importlib 按名导入）；
# 在进入 Profile 之前完成导入，避免 import 机制调用混进性能统计。
WL = importlib.import_module("01_cprofile")


# ---------------------------------------------------------------------------
# ④ pstats 过滤：只看特定文件 / 函数
# ---------------------------------------------------------------------------

def demo04_filter():
    """④ pstats 过滤：按文件名或函数名筛选行"""
    print("\n④ pstats 过滤")

    with cProfile.Profile() as pr:
        WL.main_workflow()

    stats = pstats.Stats(pr)
    stats.strip_dirs()
    stats.sort_stats("tottime")

    print("  -- 只看本文件里的函数（字符串过滤）--")
    stats.print_stats("01_cprofile")    # 文件名含 "01_cprofile" 的行

    print("  -- 只看函数名含 io 的行 --")
    stats.print_stats("io")             # 函数名含 "io" 的行

    print("  -- 前 50% 的行（浮点）--")
    stats.print_stats(0.5)              # 显示排序后前半部分


# ---------------------------------------------------------------------------
# ⑤ pstats 调用关系：谁调用了谁
# ---------------------------------------------------------------------------

def demo05_callers_callees():
    """⑤ print_callers / print_callees：追调用链"""
    print("\n⑤ 调用关系")

    with cProfile.Profile() as pr:
        WL.main_workflow()

    stats = pstats.Stats(pr)
    stats.strip_dirs()

    print("  -- slow_io 被谁调用 --")
    stats.print_callers("slow_io")

    print("  -- main_workflow 调用了谁 --")
    stats.print_callees("main_workflow")


def main():
    demo04_filter()
    demo05_callers_callees()


if __name__ == "__main__":
    main()
