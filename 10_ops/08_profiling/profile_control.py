"""②③ cProfile.run 与 Profile 对象 / context manager：控制分析范围。

Python 3.12 | 标准库 | 可单独运行：python profile_control.py
示例工作负载定义在入口 01_cprofile.py，报表里的 filename:lineno 与入口一致。
"""
import cProfile
import importlib
import pstats


# 导入口 01_cprofile.py 里的被分析函数（模块名以数字开头，用 importlib 按名导入）
WL = importlib.import_module("01_cprofile")


# ---------------------------------------------------------------------------
# ② 最简用法：cProfile.run
# ---------------------------------------------------------------------------

def demo02_run():
    """② cProfile.run：一行分析，输出到 stdout"""
    print("=" * 60)
    print("② cProfile.run（直接打印）")
    print("=" * 60)
    cProfile.run("main_workflow()", sort="cumulative")


# ---------------------------------------------------------------------------
# ③ Profile 对象 / context manager
# ---------------------------------------------------------------------------

def demo03_profile():
    """③ Profile 对象 + context manager：精确控制分析范围"""
    print("\n③ Profile 对象 + context manager")

    # 方式一：enable/disable 精确控制
    profiler = cProfile.Profile()
    profiler.enable()
    WL.main_workflow()
    profiler.disable()

    stats = pstats.Stats(profiler)
    stats.strip_dirs()
    stats.sort_stats("tottime")
    stats.print_stats(8)

    # 方式二：with 写法（更简洁，Python 3.8+）
    print("  -- with 写法 --")
    with cProfile.Profile() as pr:
        WL.main_workflow()
    pstats.Stats(pr).strip_dirs().sort_stats("cumulative").print_stats(5)


def main():
    # cProfile.run 的字符串在 __main__ 命名空间执行，单独运行时把 main_workflow 补进 __main__
    import __main__
    __main__.main_workflow = WL.main_workflow
    demo02_run()
    demo03_profile()


if __name__ == "__main__":
    main()
