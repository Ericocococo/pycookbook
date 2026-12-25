"""高阶函数阶段 1 —— 内置高阶函数与工厂模式

Python 3.12。
运行: python higher_order_basics.py
（由 01_higher_order.py 按顺序调用；也可单独运行）

演示：
  ① 函数作为参数：map / filter / sorted
  ② 函数作为返回值：工厂模式
"""


# ---------------------------------------------------------------------------
# ① 内置高阶函数：map / filter / sorted
# ---------------------------------------------------------------------------

def demo01_builtins():
    """① map / filter / sorted：Python 内置的高阶函数"""
    print("① 内置高阶函数")

    nums = [3, 1, 4, 1, 5, 9, 2, 6]

    # map(func, iterable)：对每个元素应用 func，返回惰性 map 对象
    squares = list(map(lambda x: x * x, nums))
    print(f"  map 平方:          {squares}")

    # 可以传普通函数
    words = ["hello", "WORLD", "Python"]
    lowered = list(map(str.lower, words))
    print(f"  map str.lower:     {lowered}")

    # filter(func, iterable)：保留使 func 返回 True 的元素
    evens = list(filter(lambda x: x % 2 == 0, nums))
    print(f"  filter 偶数:       {evens}")

    # filter(None, iterable)：过滤掉假值
    mixed = [0, 1, "", "hello", None, [], [1, 2], False, True]
    truthy = list(filter(None, mixed))
    print(f"  filter None（去假值）: {truthy}")

    # sorted(iterable, key=func, reverse=bool)
    words2 = ["banana", "apple", "cherry", "date"]
    by_len = sorted(words2, key=len)
    print(f"  sorted 按长度:     {by_len}")

    # 多级排序：先按长度，长度相同按字母
    by_len_then_alpha = sorted(words2, key=lambda w: (len(w), w))
    print(f"  sorted 多级:       {by_len_then_alpha}")


# ---------------------------------------------------------------------------
# ② 函数作为返回值：工厂
# ---------------------------------------------------------------------------

def make_multiplier(factor: int):
    """工厂函数：返回一个"乘以 factor"的函数"""
    def multiplier(x):
        return x * factor
    return multiplier


def make_validator(min_val: float, max_val: float):
    """返回一个范围校验函数"""
    def validate(value: float) -> bool:
        return min_val <= value <= max_val
    return validate


def demo02_factory():
    """② 函数作为返回值：工厂模式"""
    print("\n② 工厂模式")

    double = make_multiplier(2)
    triple = make_multiplier(3)
    print(f"  double(5) = {double(5)}")
    print(f"  triple(5) = {triple(5)}")

    is_percentage = make_validator(0, 100)
    is_score = make_validator(0, 10)
    print(f"  is_percentage(85)  = {is_percentage(85)}")
    print(f"  is_percentage(150) = {is_percentage(150)}")
    print(f"  is_score(9.5)      = {is_score(9.5)}")


def main():
    demo01_builtins()
    demo02_factory()


if __name__ == "__main__":
    main()
