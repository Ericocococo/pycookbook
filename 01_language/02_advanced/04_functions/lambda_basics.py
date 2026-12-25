"""lambda 阶段 1 —— 语法、key 函数与回调场景

Python 3.12。
运行: python lambda_basics.py
（由 02_lambda.py 按顺序调用；也可单独运行）

演示：
  ① 语法与等价的 def
  ② 适用场景：sorted / map / filter key 函数
  ③ 适用场景：回调与事件驱动
"""


# ---------------------------------------------------------------------------
# ① 语法与等价 def
# ---------------------------------------------------------------------------

def demo01_syntax():
    """① lambda 与等价 def 对比"""
    print("① 语法对比")

    # lambda：匿名，只有表达式
    add = lambda x, y: x + y
    print(f"  lambda add(3, 4) = {add(3, 4)}")

    # 等价的 def
    def add2(x, y):
        return x + y
    print(f"  def    add(3, 4) = {add2(3, 4)}")

    # 带默认参数
    greet = lambda name, greeting="你好": f"{greeting}，{name}！"
    print(f"  greet('Alice')         = {greet('Alice')}")
    print(f"  greet('Bob', 'Hello')  = {greet('Bob', 'Hello')}")

    # 立即调用（IIFE，很少用，但语法上合法）
    result = (lambda x: x * x)(5)
    print(f"  立即调用 (lambda x: x*x)(5) = {result}")


# ---------------------------------------------------------------------------
# ② 适用场景：key 函数
# ---------------------------------------------------------------------------

def demo02_key_functions():
    """② 最佳用途：sorted / min / max 的 key 参数"""
    print("\n② key 函数场景")

    # 按字符串长度排序
    words = ["banana", "fig", "apple", "kiwi", "cherry"]
    by_len = sorted(words, key=lambda w: len(w))
    print(f"  按长度升序: {by_len}")

    # 多字段排序：先按长度，再按字母逆序
    multi = sorted(words, key=lambda w: (len(w), [-ord(c) for c in w]))
    print(f"  多字段排序: {multi}")

    # 对象列表排序
    people = [
        {"name": "Alice", "age": 30},
        {"name": "Bob",   "age": 25},
        {"name": "Carol", "age": 35},
    ]
    by_age = sorted(people, key=lambda p: p["age"])
    print(f"  按年龄: {[p['name'] for p in by_age]}")

    youngest = min(people, key=lambda p: p["age"])
    print(f"  最年轻: {youngest['name']}")

    # groupby 配合 lambda（需要先排序）
    from itertools import groupby
    data = ["apple", "ant", "bear", "bee", "cat"]
    data.sort(key=lambda w: w[0])        # groupby 要求先排序
    for letter, group in groupby(data, key=lambda w: w[0]):
        print(f"  {letter}: {list(group)}")


# ---------------------------------------------------------------------------
# ③ 回调场景
# ---------------------------------------------------------------------------

def apply_operations(value: float, *operations) -> float:
    """依次应用一组操作（每个操作是一个函数）"""
    result = value
    for op in operations:
        result = op(result)
    return result


def demo03_callbacks():
    """③ 回调场景：lambda 作为临时处理函数"""
    print("\n③ 回调场景")

    result = apply_operations(
        10,
        lambda x: x * 2,       # 乘 2
        lambda x: x + 3,       # 加 3
        lambda x: x ** 2,      # 平方
    )
    print(f"  10 → ×2 → +3 → ² = {result}")

    # 条件过滤（比单独定义 is_even 函数更省事）
    nums = range(1, 11)
    evens = list(filter(lambda x: x % 2 == 0, nums))
    print(f"  偶数: {evens}")

    # map 变换
    hex_nums = list(map(lambda x: hex(x), [255, 256, 1024]))
    print(f"  hex: {hex_nums}")


def main():
    demo01_syntax()
    demo02_key_functions()
    demo03_callbacks()


if __name__ == "__main__":
    main()
