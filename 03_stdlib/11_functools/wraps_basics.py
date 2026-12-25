"""functools.wraps 基础 —— 元信息丢失、@wraps 修复与复制的属性

Python 3.12。
运行: python wraps_basics.py（也可由 02_wraps.py 顺序调用）

装饰器的核心问题：wrapper 函数把原函数"盖住"了，
导致 __name__ / __doc__ / __annotations__ / __module__ 都变成 wrapper 的。
@wraps(func) 把原函数的这些属性复制过来，让工具链（help、introspection、pytest）能正常工作。

演示：
  ① 不加 @wraps 的问题
  ② @wraps 修复
  ③ @wraps 复制了哪些属性
"""

import functools


# ---------------------------------------------------------------------------
# ① 不加 @wraps 的问题
# ---------------------------------------------------------------------------

def bad_log(func):
    """没有 @wraps 的装饰器"""
    def wrapper(*args, **kwargs):
        """我是 wrapper 的 docstring"""
        print(f"  [log] 调用 {func.__name__}")
        return func(*args, **kwargs)
    return wrapper


@bad_log
def add(x: int, y: int) -> int:
    """返回两数之和"""
    return x + y


def demo01_problem():
    """① 不加 @wraps 导致元信息丢失"""
    print("① 不加 @wraps 的问题")

    print(f"  add.__name__ = {add.__name__!r}")       # 'wrapper'  ← 错的
    print(f"  add.__doc__  = {add.__doc__!r}")        # wrapper 的 docstring ← 错的
    print(f"  add.__annotations__ = {add.__annotations__}")  # {} ← 丢失了
    print(f"  add(1, 2) = {add(1, 2)}")


# ---------------------------------------------------------------------------
# ② @wraps 修复
# ---------------------------------------------------------------------------

def good_log(func):
    """加了 @wraps 的装饰器"""
    @functools.wraps(func)             # 关键：复制 func 的元信息
    def wrapper(*args, **kwargs):
        """我是 wrapper 的 docstring（不会被外部看到）"""
        print(f"  [log] 调用 {func.__name__}")
        return func(*args, **kwargs)
    return wrapper


@good_log
def multiply(x: int, y: int) -> int:
    """返回两数之积"""
    return x * y


def demo02_fixed():
    """② @wraps 修复元信息"""
    print("\n② @wraps 修复")

    print(f"  multiply.__name__ = {multiply.__name__!r}")       # 'multiply' ✓
    print(f"  multiply.__doc__  = {multiply.__doc__!r}")        # 原 docstring ✓
    print(f"  multiply.__annotations__ = {multiply.__annotations__}")  # 原注解 ✓
    print(f"  multiply(3, 4) = {multiply(3, 4)}")


# ---------------------------------------------------------------------------
# ③ @wraps 复制的属性
# ---------------------------------------------------------------------------

WRAPPER_ASSIGNMENTS = functools.WRAPPER_ASSIGNMENTS   # 默认复制的属性名列表


def demo03_what_is_copied():
    """③ @wraps 默认复制的属性"""
    print("\n③ @wraps 复制的属性")

    print(f"  functools.WRAPPER_ASSIGNMENTS = {WRAPPER_ASSIGNMENTS}")
    # ('__module__', '__name__', '__qualname__', '__annotations__',
    #  '__annotate__', '__doc__', '__dict__', '__wrapped__')

    # 验证每个属性
    def original(x: int) -> str:
        """原函数文档"""
        return str(x)

    original.custom_attr = "我是自定义属性"

    @functools.wraps(original)
    def wrapper(*args, **kwargs):
        return original(*args, **kwargs)

    for attr in WRAPPER_ASSIGNMENTS:
        orig_val = getattr(original, attr, "<不存在>")
        wrap_val = getattr(wrapper, attr, "<不存在>")
        match = "✓" if orig_val == wrap_val else "✗"
        print(f"  {match} {attr}: {wrap_val!r}")

    # __wrapped__ 指向原函数
    print(f"\n  wrapper.__wrapped__ is original: {wrapper.__wrapped__ is original}")


def main():
    """顺序运行本阶段全部 demo"""
    demo01_problem()
    demo02_fixed()
    demo03_what_is_copied()


if __name__ == "__main__":
    main()
