"""生成器表达式 —— 基础：语法 / 内存 / 惰性求值

Python 3.12。运行: python genexpr_basics.py
入口 03_generator_expr.py 按原顺序调用本模块 main()。

生成器表达式：把列表推导式的 [] 换成 ()，得到惰性迭代器而非列表。
语法上与列表推导式完全对称；区别只在内存和时机。

演示：
  ① 语法对比：列表推导式 vs 生成器表达式
  ② 内存对比：不产生中间列表
  ③ 惰性求值：值在需要时才计算
"""

import sys


# ---------------------------------------------------------------------------
# ① 语法对比
# ---------------------------------------------------------------------------

def demo01_syntax():
    """① 列表推导式 vs 生成器表达式"""
    print("① 语法对比")

    data = range(1, 6)

    # 列表推导式：立即求值，返回 list
    lst = [x * x for x in data]
    print(f"  列表推导式: {lst}  type={type(lst).__name__}")

    # 生成器表达式：惰性，返回 generator
    gen = (x * x for x in data)
    print(f"  生成器表达式: {gen}  type={type(gen).__name__}")

    # 消费才能看到值
    print(f"  list(gen): {list(gen)}")

    # 带条件过滤
    evens = [x for x in range(10) if x % 2 == 0]
    evens_g = (x for x in range(10) if x % 2 == 0)
    print(f"  过滤偶数 list:  {evens}")
    print(f"  过滤偶数 gen:   {list(evens_g)}")


# ---------------------------------------------------------------------------
# ② 内存对比
# ---------------------------------------------------------------------------

def demo02_memory():
    """② 内存对比：生成器表达式不产生中间列表"""
    print("\n② 内存对比（n=1_000_000）")

    n = 1_000_000

    lst = [x * 2 for x in range(n)]
    gen = (x * 2 for x in range(n))

    print(f"  list sys.getsizeof: {sys.getsizeof(lst):>10,} bytes")
    print(f"  gen  sys.getsizeof: {sys.getsizeof(gen):>10,} bytes")

    del lst                               # 及时释放


# ---------------------------------------------------------------------------
# ③ 惰性求值
# ---------------------------------------------------------------------------

def demo03_lazy():
    """③ 惰性：值在 next() 时才计算"""
    print("\n③ 惰性求值演示")

    def expensive(x):
        print(f"  [计算] x={x}")
        return x * x

    gen = (expensive(x) for x in range(4))
    print("  生成器创建完毕，还没有计算任何值")

    print("  取第一个:", next(gen))
    print("  取第二个:", next(gen))
    # 只计算了 2 次，剩余 2 次等待消费


def main():
    demo01_syntax()
    demo02_memory()
    demo03_lazy()


if __name__ == "__main__":
    main()
