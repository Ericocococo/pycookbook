"""生成器表达式 —— 进阶：链式组合 / 配合内置函数 / 一次性消费

Python 3.12。运行: python genexpr_advanced.py
入口 03_generator_expr.py 按原顺序调用本模块 main()。

演示：
  ④ 链式组合：多个生成器表达式串联
  ⑤ 配合内置函数：sum / any / all / max / min
  ⑥ 注意：生成器表达式只能遍历一次
"""


# ---------------------------------------------------------------------------
# ④ 链式组合
# ---------------------------------------------------------------------------

def demo04_chain():
    """④ 生成器表达式串联，构成零中间列表的管道"""
    print("\n④ 链式组合")

    # 原始数据
    raw = ("  Hello, World!  ", "  Python  ", "  foo bar  ")

    # 每个步骤都是惰性的，只在最终 list() 时触发
    stripped = (s.strip() for s in raw)
    upper = (s.upper() for s in stripped)
    result = [s for s in upper if len(s) > 5]

    print(f"  结果: {result}")


# ---------------------------------------------------------------------------
# ⑤ 配合内置函数
# ---------------------------------------------------------------------------

def demo05_builtins():
    """⑤ sum / any / all / max / min 都接受可迭代对象"""
    print("\n⑤ 配合内置函数")

    nums = range(1, 101)

    # sum 直接传生成器表达式，不产生中间列表
    total = sum(x * x for x in nums)
    print(f"  1..100 的平方和: {total}")

    words = ["", "hello", "", "world", "python"]

    # any/all 短路求值——找到第一个满足条件就停
    has_empty = any(w == "" for w in words)
    all_non_empty = all(w != "" for w in words)
    print(f"  有空字符串: {has_empty}")
    print(f"  全非空:     {all_non_empty}")

    # max/min 也接受生成器
    longest = max(words, key=len)
    print(f"  最长单词: {longest!r}")

    # 注意：当生成器表达式是函数的唯一参数时，可以省略外层括号
    s = sum(x for x in range(10))        # 不写成 sum((x for x in range(10)))
    print(f"  sum(x for x in range(10)): {s}")


# ---------------------------------------------------------------------------
# ⑥ 只能遍历一次
# ---------------------------------------------------------------------------

def demo06_one_pass():
    """⑥ 生成器只能遍历一次，耗尽后再迭代得到空"""
    print("\n⑥ 只能遍历一次")

    gen = (x for x in range(5))

    print(f"  第一次 list(): {list(gen)}")
    print(f"  第二次 list(): {list(gen)}  ← 已耗尽，返回空列表")

    # 如果需要多次遍历，存成 list，或者每次重新创建生成器表达式
    data = range(5)
    print("  重新创建生成器表达式（推荐）:")
    print(f"    第一次: {list(x for x in data)}")
    print(f"    第二次: {list(x for x in data)}")


def main():
    demo04_chain()
    demo05_builtins()
    demo06_one_pass()


if __name__ == "__main__":
    main()
