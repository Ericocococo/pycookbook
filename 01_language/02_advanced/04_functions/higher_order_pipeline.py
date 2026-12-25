"""高阶函数阶段 2 —— 自定义组合、分发表与策略模式

Python 3.12。
运行: python higher_order_pipeline.py
（由 01_higher_order.py 按顺序调用；也可单独运行）

演示：
  ③ 自定义高阶函数：apply_twice / compose / pipeline
  ④ 函数列表与分发表
  ⑤ 实际场景：策略模式（替代 if/elif 链）
"""


# ---------------------------------------------------------------------------
# ③ 自定义高阶函数
# ---------------------------------------------------------------------------

def apply_twice(func, x):
    """把 func 应用两次"""
    return func(func(x))


def compose(*funcs):
    """函数组合：compose(f, g, h)(x) = f(g(h(x)))"""
    def composed(x):
        result = x
        for f in reversed(funcs):       # 从右到左应用
            result = f(result)
        return result
    return composed


def pipeline(value, *funcs):
    """管道：pipeline(x, f, g, h) = h(g(f(x)))，从左到右"""
    result = value
    for f in funcs:
        result = f(result)
    return result


def demo03_custom():
    """③ 自定义高阶函数：apply_twice / compose / pipeline"""
    print("\n③ 自定义高阶函数")

    print(f"  apply_twice(str.upper, 'hello') = {apply_twice(str.upper, 'hello')}")
    print(f"  apply_twice(lambda x: x+1, 5)  = {apply_twice(lambda x: x + 1, 5)}")

    # 函数组合
    add1 = lambda x: x + 1
    mul2 = lambda x: x * 2
    sq = lambda x: x * x

    # compose(f, g)(x) = f(g(x))
    f = compose(sq, add1, mul2)          # sq(add1(mul2(x)))
    print(f"  compose(sq, add1, mul2)(3) = {f(3)}")  # sq(add1(6)) = sq(7) = 49

    # pipeline 从左到右更直观
    result = pipeline(3, mul2, add1, sq)  # sq(add1(mul2(3))) = sq(7) = 49
    print(f"  pipeline(3, mul2, add1, sq) = {result}")


# ---------------------------------------------------------------------------
# ④ 函数列表与分发表
# ---------------------------------------------------------------------------

def demo04_dispatch_table():
    """④ 函数放进字典：分发表替代长 if/elif"""
    print("\n④ 分发表")

    # 把操作名映射到函数——新增操作只需往字典加一行
    operations = {
        "add":  lambda a, b: a + b,
        "sub":  lambda a, b: a - b,
        "mul":  lambda a, b: a * b,
        "div":  lambda a, b: a / b if b != 0 else float("inf"),
        "pow":  lambda a, b: a ** b,
        "max":  max,
        "min":  min,
    }

    test_cases = [
        ("add", 3, 4),
        ("mul", 5, 6),
        ("pow", 2, 10),
        ("max", 7, 3),
        ("unknown", 1, 2),
    ]

    for op, a, b in test_cases:
        func = operations.get(op)
        if func:
            print(f"  {op}({a}, {b}) = {func(a, b)}")
        else:
            print(f"  {op!r}: 未知操作")


# ---------------------------------------------------------------------------
# ⑤ 实际场景：策略模式
# ---------------------------------------------------------------------------

def strategy_discount(items: list[dict], discount_func) -> float:
    """结算函数：接收商品列表和折扣策略函数"""
    total = sum(item["price"] * item["qty"] for item in items)
    return discount_func(total)


# 各种折扣策略（可随意替换，不改结算逻辑）
def no_discount(total):    return total
def vip_discount(total):   return total * 0.8
def coupon_50(total):      return max(0, total - 50)
def tiered(total):         return total * (0.7 if total > 300 else 0.9 if total > 100 else 1.0)


def demo05_strategy():
    """⑤ 策略模式：折扣规则作为参数传入"""
    print("\n⑤ 策略模式：折扣")

    cart = [
        {"name": "Python书", "price": 89, "qty": 2},
        {"name": "键盘",      "price": 150, "qty": 1},
    ]

    strategies = {
        "无折扣":   no_discount,
        "VIP 8折":  vip_discount,
        "满减50元": coupon_50,
        "阶梯折扣": tiered,
    }

    for name, func in strategies.items():
        price = strategy_discount(cart, func)
        print(f"  {name:8s}: ¥{price:.2f}")


def main():
    demo03_custom()
    demo04_dispatch_table()
    demo05_strategy()


if __name__ == "__main__":
    main()
