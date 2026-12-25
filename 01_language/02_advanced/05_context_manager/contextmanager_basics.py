"""@contextmanager 阶段 1 —— 最简写法、执行顺序与异常处理

Python 3.12。
运行: python contextmanager_basics.py
（由 02_contextmanager.py 按顺序调用；也可单独运行）

演示：
  ① 最简 @contextmanager
  ② yield 之前/之后的执行顺序
  ③ 正确处理异常（try/finally vs try/except/yield）
"""

from contextlib import contextmanager


# ---------------------------------------------------------------------------
# ① 最简 @contextmanager
# ---------------------------------------------------------------------------

@contextmanager
def simple_cm():
    print("  [enter] 准备资源")
    yield "资源对象"                     # yield 的值绑定到 as 变量
    print("  [exit]  释放资源")


def demo01_basic():
    """① 最简 @contextmanager"""
    print("① 最简 @contextmanager")

    with simple_cm() as resource:
        print(f"  with 块内: resource = {resource!r}")

    print("  with 块后正常继续")


# ---------------------------------------------------------------------------
# ② 执行顺序
# ---------------------------------------------------------------------------

@contextmanager
def tracer(name: str):
    """用来演示执行顺序的上下文管理器"""
    print(f"  [{name}] __enter__ 开始")
    try:
        yield name
    finally:
        print(f"  [{name}] __exit__ 结束")


def demo02_order():
    """② 执行顺序：嵌套时从外到内进入，从内到外退出"""
    print("\n② 执行顺序")

    with tracer("外层") as outer:
        print(f"  外层 as 变量: {outer!r}")
        with tracer("内层") as inner:
            print(f"  内层 as 变量: {inner!r}")
            print("  with 块最深处")


# ---------------------------------------------------------------------------
# ③ 异常处理
# ---------------------------------------------------------------------------

@contextmanager
def safe_open(path: str):
    """带异常处理的文件管理器（正确写法）"""
    f = None
    try:
        f = open(path)
        yield f
    except FileNotFoundError:
        print(f"  [safe_open] 文件不存在: {path!r}")
        yield None                       # 让 with 块能运行（以 None 进入）
    finally:
        if f:
            f.close()
            print(f"  [safe_open] 已关闭")


@contextmanager
def suppress_cm(*exc_types):
    """抑制指定异常的 @contextmanager 版本"""
    try:
        yield
    except exc_types:
        pass                             # 吃掉异常，继续执行


def demo03_exception():
    """③ 异常处理"""
    print("\n③ 异常处理")

    # with 块内抛异常——finally 保证执行
    @contextmanager
    def risky():
        print("  [risky] 进入")
        try:
            yield
        finally:
            print("  [risky] 退出（finally 保证）")

    try:
        with risky():
            print("  [risky] 抛出异常")
            raise ValueError("演示")
    except ValueError:
        print("  ValueError 在外部被捕获")

    # 抑制异常
    print()
    with suppress_cm(ZeroDivisionError):
        result = 1 / 0                   # 被 suppress_cm 吃掉
    print("  ZeroDivisionError 被抑制，继续执行")


def main():
    demo01_basic()
    demo02_order()
    demo03_exception()


if __name__ == "__main__":
    main()
