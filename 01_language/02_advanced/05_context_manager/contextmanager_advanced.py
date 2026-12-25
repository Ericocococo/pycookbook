"""@contextmanager 阶段 2 —— 类写法对比与临时状态管理

Python 3.12。
运行: python contextmanager_advanced.py
（由 02_contextmanager.py 按顺序调用；也可单独运行）

演示：
  ④ @contextmanager 与 class 写法对比
  ⑤ 实际场景 A：临时改变工作目录
  ⑥ 实际场景 B：计时器（可重用）
  ⑦ 实际场景 C：临时 mock 补丁
"""

import os
import time
from contextlib import contextmanager


# ---------------------------------------------------------------------------
# ④ @contextmanager vs 类写法
# ---------------------------------------------------------------------------

def demo04_vs_class():
    """④ @contextmanager 与类写法对比"""
    print("\n④ @contextmanager vs 类写法")

    # 类写法（繁琐但功能完整）
    class Timer:
        def __enter__(self):
            self._start = time.perf_counter()
            return self
        def __exit__(self, *_):
            self.elapsed = time.perf_counter() - self._start
            return False

    # @contextmanager 写法（简洁）
    @contextmanager
    def timer():
        start = time.perf_counter()
        try:
            yield
        finally:
            elapsed = time.perf_counter() - start
            print(f"  耗时: {elapsed * 1000:.3f} ms")

    with timer():
        _ = sum(range(1_000_000))

    # 类写法的优势：可以在 with 块后访问 .elapsed
    with Timer() as t:
        _ = sum(range(1_000_000))
    print(f"  类写法 elapsed: {t.elapsed * 1000:.3f} ms")


# ---------------------------------------------------------------------------
# ⑤ 实际场景：临时切换工作目录
# ---------------------------------------------------------------------------

@contextmanager
def chdir(path: str):
    """临时切换工作目录，退出后自动恢复"""
    old_dir = os.getcwd()
    try:
        os.chdir(path)
        print(f"  [chdir] 切换到: {os.getcwd()}")
        yield
    finally:
        os.chdir(old_dir)
        print(f"  [chdir] 恢复到: {os.getcwd()}")


def demo05_chdir():
    """⑤ 临时切换工作目录"""
    print("\n⑤ 临时切换工作目录")
    original = os.getcwd()
    print(f"  原始目录: {original}")

    with chdir(os.path.dirname(os.path.abspath(__file__))):
        print(f"  with 块内: {os.getcwd()}")

    print(f"  with 块后: {os.getcwd()}")
    assert os.getcwd() == original


# ---------------------------------------------------------------------------
# ⑥ 实际场景：可重用计时器（返回 dict 供 with 块后读取）
# ---------------------------------------------------------------------------

@contextmanager
def measure(label: str = ""):
    """计时器，with 块后可读取 result['elapsed_ms']"""
    result = {}
    start = time.perf_counter()
    try:
        yield result                     # 传入可变容器，让 with 块后也能访问
    finally:
        result["elapsed_ms"] = (time.perf_counter() - start) * 1000
        tag = f"[{label}] " if label else ""
        print(f"  {tag}耗时 {result['elapsed_ms']:.3f} ms")


def demo06_measure():
    """⑥ 可重用计时器"""
    print("\n⑥ 计时器")

    with measure("矩阵求和") as r:
        total = sum(i * i for i in range(500_000))

    print(f"  总和: {total}  (通过 result 对象访问耗时: {r['elapsed_ms']:.3f} ms)")


# ---------------------------------------------------------------------------
# ⑦ 实际场景：临时 mock 属性
# ---------------------------------------------------------------------------

@contextmanager
def patch_attr(obj, attr: str, new_value):
    """临时替换对象属性，退出后还原"""
    original = getattr(obj, attr)
    setattr(obj, attr, new_value)
    try:
        yield
    finally:
        setattr(obj, attr, original)


class Config:
    DEBUG = False
    DB_URL = "postgresql://prod/mydb"


def demo07_patch():
    """⑦ 临时 mock 属性（测试中常用）"""
    print("\n⑦ 临时 mock 属性")

    print(f"  原始 Config.DEBUG = {Config.DEBUG}")
    with patch_attr(Config, "DEBUG", True):
        print(f"  with 块内 Config.DEBUG = {Config.DEBUG}")
    print(f"  with 块后 Config.DEBUG = {Config.DEBUG}")


def main():
    demo04_vs_class()
    demo05_chdir()
    demo06_measure()
    demo07_patch()


if __name__ == "__main__":
    main()
