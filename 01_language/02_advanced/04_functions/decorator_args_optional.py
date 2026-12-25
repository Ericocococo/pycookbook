"""带参装饰器阶段 3 —— 可选参数装饰器

Python 3.12。
运行: python decorator_args_optional.py
（由 05_decorator_args.py 按顺序调用；也可单独运行）

演示：
  ⑤ 可选参数装饰器：@deco 和 @deco() 都能用
"""

import functools


# ---------------------------------------------------------------------------
# ⑤ 可选参数装饰器：@deco 和 @deco() 都能用
# ---------------------------------------------------------------------------

def optional_debug(func=None, *, verbose: bool = False):
    """可选参数装饰器——支持两种用法：
      @optional_debug
      @optional_debug(verbose=True)
    """
    # 如果直接作为 @optional_debug 使用（func 非 None）
    if func is None:
        # 作为 @optional_debug(...) 使用，返回真正的 decorator
        return functools.partial(optional_debug, verbose=verbose)

    # 此时 func 就是被装饰的函数
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        if verbose:
            print(f"  [DEBUG] 调用 {func.__name__}{args} {kwargs}")
        result = func(*args, **kwargs)
        if verbose:
            print(f"  [DEBUG] 返回 {result!r}")
        return result
    return wrapper


@optional_debug
def add(a, b):
    return a + b


@optional_debug(verbose=True)
def mul(a, b):
    return a * b


def demo05_optional_args():
    """⑤ 可选参数：@deco 和 @deco() 都能用"""
    print("\n⑤ 可选参数装饰器")
    print(f"  add(1, 2) = {add(1, 2)}")    # 无 verbose，静默
    mul(3, 4)                               # verbose=True，打印调试


def main():
    demo05_optional_args()


if __name__ == "__main__":
    main()
