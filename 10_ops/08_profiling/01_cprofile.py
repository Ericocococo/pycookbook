"""cProfile + pstats 性能分析

依赖: pip install snakeviz   （可视化，可选）
Python 3.12。运行: python 01_cprofile.py

cProfile  — 采集器：统计每个函数的调用次数和耗时
pstats    — 报表工具：读取 cProfile 结果并格式化输出
两者配套使用，cProfile 采集，pstats 呈现。

命令行用法：
    python -m cProfile -s cumtime script.py        # 按累计时间排序
    python -m cProfile -s tottime script.py        # 按自身时间排序
    python -m cProfile -o result.prof script.py    # 输出到文件
    snakeviz result.prof                           # 浏览器可视化火焰图
"""
import cProfile
import io
import pathlib
import pstats
import sys

DATA_DIR = pathlib.Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------------------------------
# 被分析的示例代码（故意制造慢点）
# ---------------------------------------------------------------------------

def slow_io(n=200_000):
    result = ""
    for i in range(n):
        result += str(i)
    return result


def fast_io(n=200_000):
    return "".join(str(i) for i in range(n))


def compute(n=500):
    total = 0
    for i in range(n):
        for j in range(n):
            total += i * j
    return total


def main_workflow():
    slow_io()
    fast_io()
    compute()


# 示例工作负载保留在入口文件：cProfile 报表里的 filename:lineno 与演示文案、
# 过滤条件对应；各阶段模块通过 importlib 复用这里的函数，拆分前后定位一致。
def main():
    from explain_stats_fields import demo01_explain
    from profile_control import demo02_run, demo03_profile
    from save_and_compare import demo06_save_and_merge, demo07_vs_timeit
    from stats_filtering import demo04_filter, demo05_callers_callees

    demo01_explain()
    demo02_run()
    demo03_profile()
    demo04_filter()
    demo05_callers_callees()
    demo06_save_and_merge()
    demo07_vs_timeit()


if __name__ == "__main__":
    main()
