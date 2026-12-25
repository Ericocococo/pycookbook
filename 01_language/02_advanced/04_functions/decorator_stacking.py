"""无参装饰器阶段 3 —— 堆叠多个装饰器

Python 3.12。
运行: python decorator_stacking.py
（由 04_decorator.py 按顺序调用；也可单独运行）

演示：
  ⑥ 堆叠多个装饰器的执行顺序
"""

import functools


# ---------------------------------------------------------------------------
# ⑥ 堆叠多个装饰器
# ---------------------------------------------------------------------------

def bold(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return f"**{func(*args, **kwargs)}**"
    return wrapper


def italic(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return f"_{func(*args, **kwargs)}_"
    return wrapper


@bold
@italic
def say(text: str) -> str:
    return text


def demo06_stacking():
    """⑥ 堆叠：从下往上应用，从外往里执行"""
    print("\n⑥ 堆叠多个装饰器")

    # @bold @italic func 等价于 bold(italic(func))
    # 调用时：bold.wrapper → italic.wrapper → func
    print(f"  @bold @italic say('hello') = {say('hello')}")

    # 验证顺序
    def mark(label):
        def deco(func):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                print(f"    [{label}] 进入")
                r = func(*args, **kwargs)
                print(f"    [{label}] 退出")
                return r
            return wrapper
        return deco

    @mark("A")
    @mark("B")
    @mark("C")
    def target():
        print("    [target] 执行")

    target()
    # 输出顺序：A进 → B进 → C进 → target → C退 → B退 → A退


def main():
    demo06_stacking()


if __name__ == "__main__":
    main()
