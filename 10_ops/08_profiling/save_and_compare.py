"""⑥⑦ 保存 / 重定向 / 合并，以及 cProfile 与 timeit 对比。

Python 3.12 | 标准库 | 可单独运行：python save_and_compare.py
示例工作负载定义在入口 01_cprofile.py，报表里的 filename:lineno 与入口一致。
"""
import cProfile
import importlib
import io
import pstats


# 导入口 01_cprofile.py 里的被分析函数（模块名以数字开头，用 importlib 按名导入）
WL = importlib.import_module("01_cprofile")


# ---------------------------------------------------------------------------
# ⑥ 保存 .prof + 输出重定向 + 合并多次运行
# ---------------------------------------------------------------------------

def demo06_save_and_merge():
    """⑥ 保存 .prof、重定向输出、合并多次运行结果"""
    data_dir = WL.DATA_DIR
    print("\n⑥ 保存 / 重定向 / 合并")
    prof1 = data_dir / "run1.prof"
    prof2 = data_dir / "run2.prof"

    with cProfile.Profile() as pr1:
        WL.main_workflow()
    pr1.dump_stats(str(prof1))

    with cProfile.Profile() as pr2:
        WL.slow_io(100_000)
    pr2.dump_stats(str(prof2))

    print(f"  已保存: {prof1.name}, {prof2.name}")
    print(f"  可视化: snakeviz {prof1}")

    # 输出重定向到字符串（日志 / 存文件用）
    buf = io.StringIO()
    pstats.Stats(str(prof1), stream=buf).strip_dirs().sort_stats("tottime").print_stats(3)
    report = buf.getvalue()
    print(f"  捕获报表 {len(report)} 字符，前两行:")
    for line in report.splitlines()[:2]:
        print(f"    {line}")

    # 合并两次运行：Stats 可接收多个文件，自动累加
    print("  -- 合并两次运行 --")
    merged = pstats.Stats(str(prof1), str(prof2))
    merged.strip_dirs().sort_stats("tottime").print_stats("slow_io")


# ---------------------------------------------------------------------------
# ⑦ 与 timeit 对比
# ---------------------------------------------------------------------------

def demo07_vs_timeit():
    """⑦ cProfile vs timeit：定位 vs 精确计时"""
    print("\n⑦ cProfile vs timeit")

    import timeit
    t = timeit.timeit("'-'.join(str(i) for i in range(1000))", number=1000)
    print(f"  timeit（1000次）: {t*1000:.2f} ms")

    print("""
  cProfile         → 整体分析，找慢在哪个函数    （全局视角）
  timeit           → 精确测量某个表达式           （局部精确）
  line_profiler    → 行级分析，cProfile 定位后再用（第三方）
""")


def main():
    demo06_save_and_merge()
    demo07_vs_timeit()


if __name__ == "__main__":
    main()
