"""无参装饰器阶段 1 —— 装饰器本质、@wraps 与计时器

Python 3.12。
运行: python decorator_basics.py
（由 04_decorator.py 按顺序调用；也可单独运行）

演示：
  ① 装饰器本质：手动等价写法
  ② @wraps：保留函数元信息（为什么必须加）
  ③ 实用 demo A：计时器
"""

import time
import functools


# ---------------------------------------------------------------------------
# ① 装饰器本质
# ---------------------------------------------------------------------------

def shout(func):
    """简单装饰器：把函数返回值转成大写"""
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return str(result).upper()
    return wrapper


def demo01_basic():
    """① 装饰器本质：@deco 等价于 func = deco(func)"""
    print("① 装饰器本质")

    # 手动等价写法
    def greet(name: str) -> str:
        return f"hello, {name}"

    shouted_greet = shout(greet)        # 等价于 @shout
    print(f"  手动: {shouted_greet('alice')}")

    # 语法糖写法
    @shout
    def greet2(name: str) -> str:
        return f"hello, {name}"

    print(f"  @deco: {greet2('alice')}")

    # 装饰后 greet2 已经是 wrapper，不是原来的 greet2
    print(f"  greet2.__name__ = {greet2.__name__!r}")   # 'wrapper'，元信息丢失了！


# ---------------------------------------------------------------------------
# ② @wraps
# ---------------------------------------------------------------------------

def better_shout(func):
    """加了 @wraps 的装饰器：保留元信息"""
    @functools.wraps(func)              # 把 func 的元信息复制给 wrapper
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return str(result).upper()
    return wrapper


@better_shout
def greet_polite(name: str) -> str:
    """礼貌地问候"""
    return f"hello, {name}"


def demo02_wraps():
    """② @wraps 保留 __name__ / __doc__ / __wrapped__"""
    print("\n② @wraps 的重要性")

    print(f"  greet_polite('Bob') = {greet_polite('Bob')}")
    print(f"  __name__     = {greet_polite.__name__!r}")      # 'greet_polite'，正确
    print(f"  __doc__      = {greet_polite.__doc__!r}")       # 原 docstring
    print(f"  __wrapped__  = {greet_polite.__wrapped__}")     # 原函数引用


# ---------------------------------------------------------------------------
# ③ 计时器
# ---------------------------------------------------------------------------

def timeit(func):
    """计时装饰器：打印函数耗时"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"  [{func.__name__}] 耗时 {elapsed * 1000:.3f} ms")
        return result
    return wrapper


@timeit
def slow_sum(n: int) -> int:
    """模拟耗时计算"""
    total = 0
    for i in range(n):
        total += i
    return total


def demo03_timeit():
    """③ 计时器装饰器"""
    print("\n③ 计时器")
    result = slow_sum(1_000_000)
    print(f"  结果: {result}")


def main():
    demo01_basic()
    demo02_wraps()
    demo03_timeit()


if __name__ == "__main__":
    main()
