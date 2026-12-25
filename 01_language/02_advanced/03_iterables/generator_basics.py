"""生成器函数 —— 基础：执行流程 / 内存优势 / send 双向通道

Python 3.12。运行: python generator_basics.py
入口 02_generator_func.py 按原顺序调用本模块 main()。

生成器函数：含有 yield 表达式的函数。
调用它不执行函数体，而是返回一个生成器对象（既是 Iterable 又是 Iterator）。
每次 next() 从上次 yield 处恢复执行，再次遇到 yield 时挂起并返回值。

演示：
  ① 最简生成器 + 执行流程对比
  ② 内存优势：生成器 vs 列表
  ③ send()：向生成器传值（双向通道）
"""

import sys


# ---------------------------------------------------------------------------
# ① 最简生成器 + 执行流程
# ---------------------------------------------------------------------------

def simple_gen():
    """最简生成器：三步走"""
    print("  [gen] 开始执行")
    yield 1
    print("  [gen] 第一个 yield 之后")
    yield 2
    print("  [gen] 第二个 yield 之后，函数结束")


def demo01_basic():
    """① 生成器执行流程：调用 next 才驱动"""
    print("① 最简生成器执行流程")

    g = simple_gen()
    print("  调用函数后，函数体还没执行，g =", g)

    print("  第一次 next:")
    v = next(g)
    print(f"  next() 返回: {v}")

    print("  第二次 next:")
    v = next(g)
    print(f"  next() 返回: {v}")

    print("  第三次 next（函数执行完毕后会 StopIteration）:")
    try:
        next(g)
    except StopIteration as e:
        print(f"  StopIteration，value={e.value}")   # 函数 return 的值在这里


# ---------------------------------------------------------------------------
# ② 内存优势
# ---------------------------------------------------------------------------

def range_list(n: int) -> list:
    """把所有值装入列表——一次性占用 O(n) 内存"""
    result = []
    for i in range(n):
        result.append(i * i)
    return result


def range_gen(n: int):
    """惰性生成——每次只持有一个值"""
    for i in range(n):
        yield i * i


def demo02_memory():
    """② 内存对比：生成器 vs 列表"""
    print("\n② 内存占用对比（n=1_000_000）")

    n = 1_000_000
    lst = range_list(n)
    gen = range_gen(n)

    # sys.getsizeof 只看对象自身大小（不含列表元素内存）
    # 但生成器对象极小；list 对象本身就很大
    print(f"  list  sys.getsizeof: {sys.getsizeof(lst):>10,} bytes")
    print(f"  gen   sys.getsizeof: {sys.getsizeof(gen):>10,} bytes")

    # 消费前 5 个
    print("  前 5 个平方数:", [next(gen) for _ in range(5)])


# ---------------------------------------------------------------------------
# ③ send()：双向通道
# ---------------------------------------------------------------------------

def echo_gen():
    """接收 send 进来的值，加工后 yield 出去。

    yield 表达式本身是双向的：
      - next(g) 等价于 g.send(None)，驱动到下一个 yield
      - g.send(value) 把 value 塞进 yield 表达式，作为其"返回值"
    """
    received = None
    while True:
        # yield 右侧的值发给调用方，左侧的值来自 send()
        received = yield f"echo: {received}"


def demo03_send():
    """③ send()：向生成器注入值"""
    print("\n③ send() 双向通道")

    g = echo_gen()
    # 第一次必须用 next() 或 send(None) 推进到第一个 yield
    print(" ", next(g))                  # echo: None
    print(" ", g.send("hello"))          # echo: hello
    print(" ", g.send("world"))          # echo: world
    g.close()


def main():
    demo01_basic()
    demo02_memory()
    demo03_send()


if __name__ == "__main__":
    main()
