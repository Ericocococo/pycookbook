"""functools.partial 基础 —— 偏函数用法、属性、等价写法与关键字参数

Python 3.12。
运行: python partial_basics.py（也可由 01_partial.py 顺序调用）

partial(func, *args, **kwargs) 返回一个新的可调用对象，
调用时会把预先绑定的参数与新传入的参数合并。

演示：
  ① 基本用法：固定位置参数 / 关键字参数
  ② partial 对象的属性：func / args / keywords
  ③ partial vs lambda vs def 三种等价写法
  ④ 固定关键字参数（常见场景）
"""

import functools
import math


# ---------------------------------------------------------------------------
# ① 基本用法
# ---------------------------------------------------------------------------

def power(base: float, exp: float) -> float:
    return base ** exp


def _log(x: float, base: float = math.e) -> float:
    """支持关键字 base 的对数包装

    math.log 的 base 是位置参数（不能写 base=10），
    包一层普通函数后就能用 partial 绑定关键字参数，且模块级函数可 pickle。
    """
    return math.log(x, base)


def demo01_basic():
    """① 固定位置参数 / 关键字参数"""
    print("① 基本用法")

    # 固定第一个位置参数 base=2
    square = functools.partial(power, exp=2)       # 固定关键字参数
    cube = functools.partial(power, exp=3)

    print(f"  square(4) = {square(4)}")   # power(4, exp=2)
    print(f"  cube(3)   = {cube(3)}")     # power(3, exp=3)

    # 也可以固定位置参数
    two_to = functools.partial(power, 2)  # 固定 base=2（位置参数）
    print(f"  two_to(10) = {two_to(10)}") # power(2, 10) = 1024


# ---------------------------------------------------------------------------
# ② partial 对象的属性
# ---------------------------------------------------------------------------

def demo02_attributes():
    """② partial 对象有 .func / .args / .keywords"""
    print("\n② partial 对象属性")

    def greet(prefix: str, name: str, punctuation: str = "!") -> str:
        return f"{prefix} {name}{punctuation}"

    hello = functools.partial(greet, "Hello", punctuation=".")

    print(f"  hello.func:     {hello.func}")
    print(f"  hello.args:     {hello.args}")
    print(f"  hello.keywords: {hello.keywords}")
    print(f"  hello('Alice')  = {hello('Alice')}")

    # partial 对象是 callable
    print(f"  callable(hello): {callable(hello)}")


# ---------------------------------------------------------------------------
# ③ partial vs lambda vs def
# ---------------------------------------------------------------------------

def demo03_equivalents():
    """③ 三种等价写法：partial / lambda / def"""
    print("\n③ partial vs lambda vs def")

    # 目标：创建"以 10 为底的对数"函数

    # lambda（最简洁，但不能 pickle，无 __name__）
    log10_lambda = lambda x: math.log(x, 10)

    # partial（可 pickle，有 func/args 属性，无自定义 __name__）
    log10_partial = functools.partial(_log, base=10)

    # def（最明确，有 __doc__，有 __name__）
    def log10_def(x: float) -> float:
        return math.log(x, 10)

    for fn, name in [(log10_lambda, "lambda"), (log10_partial, "partial"), (log10_def, "def")]:
        print(f"  {name:8s} log10(1000) = {fn(1000)}")

    # partial 的优势：可序列化（用于 multiprocessing）
    import pickle
    pickled = pickle.dumps(log10_partial)
    restored = pickle.loads(pickled)
    print(f"  pickle 往返 log10(100) = {restored(100)}")


# ---------------------------------------------------------------------------
# ④ 固定关键字参数
# ---------------------------------------------------------------------------

def demo04_keyword_args():
    """④ 最常用的场景：固定常用关键字参数"""
    print("\n④ 固定关键字参数")

    # sorted 的专用版本
    reverse_sorted = functools.partial(sorted, reverse=True)
    print(f"  reverse_sorted([3,1,4,1,5]): {reverse_sorted([3,1,4,1,5])}")

    # print 预设分隔符和结尾符
    print_csv = functools.partial(print, sep=", ", end="\n")
    print("  print_csv:", end=" ")
    print_csv("Alice", 30, "工程师")

    # open 预设编码
    open_utf8 = functools.partial(open, encoding="utf-8", errors="replace")
    # 调用时只需传路径和模式
    # with open_utf8("data.txt", "r") as f: ...

    # int 预设进制（字符串转整数）
    from_hex = functools.partial(int, base=16)
    from_bin = functools.partial(int, base=2)
    print(f"  from_hex('FF') = {from_hex('FF')}")
    print(f"  from_bin('1010') = {from_bin('1010')}")


def main():
    """顺序运行本阶段全部 demo"""
    demo01_basic()
    demo02_attributes()
    demo03_equivalents()
    demo04_keyword_args()


if __name__ == "__main__":
    main()
