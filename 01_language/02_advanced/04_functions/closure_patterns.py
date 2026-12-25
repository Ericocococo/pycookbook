"""闭包阶段 2 —— 工厂模式、循环陷阱与类对比

Python 3.12。
运行: python closure_patterns.py
（由 03_closure.py 按顺序调用；也可单独运行）

演示：
  ④ 工厂模式：生成专用函数
  ⑤ 经典陷阱：循环里的闭包（与 lambda 同款坑）
  ⑥ 闭包 vs 类：什么时候各自更合适
"""


# ---------------------------------------------------------------------------
# ④ 工厂模式
# ---------------------------------------------------------------------------

def make_multiplier(factor: float):
    """生成"乘以 factor"的函数"""
    def mul(x):
        return x * factor
    return mul


def make_validator(min_val, max_val, name: str = "值"):
    """生成带描述的范围校验函数"""
    def validate(value) -> tuple[bool, str]:
        if min_val <= value <= max_val:
            return True, f"{name} {value} 合法"
        return False, f"{name} {value} 超出范围 [{min_val}, {max_val}]"
    return validate


def demo04_factory():
    """④ 工厂：生成带预设参数的专用函数"""
    print("\n④ 工厂模式")

    double = make_multiplier(2)
    tax = make_multiplier(1.13)         # 含税价
    print(f"  double(5) = {double(5)}")
    print(f"  税后 100  = {tax(100):.2f}")

    check_age = make_validator(0, 120, "年龄")
    check_pct = make_validator(0.0, 1.0, "百分比")

    for age in [25, -1, 150]:
        ok, msg = check_age(age)
        print(f"  {'✓' if ok else '✗'} {msg}")

    for pct in [0.5, 1.5]:
        ok, msg = check_pct(pct)
        print(f"  {'✓' if ok else '✗'} {msg}")


# ---------------------------------------------------------------------------
# ⑤ 循环陷阱
# ---------------------------------------------------------------------------

def demo05_loop_trap():
    """⑤ 经典陷阱：循环里创建的闭包共享同一个变量"""
    print("\n⑤ 循环陷阱")

    # 所有 action 都引用同一个 i（Python 的 for 变量没有块作用域）
    actions_bad = []
    for i in range(3):
        def action():
            return i                     # 捕获的是变量 i，不是当时的值
        actions_bad.append(action)

    # 循环结束后 i=2，所有 action() 都返回 2
    print(f"  坏写法: {[a() for a in actions_bad]}")   # [2, 2, 2]

    # 修复 A：用工厂函数，每次调用创建新的作用域
    def make_action(val):
        def action():
            return val                   # 捕获的是 val，每次调用 make_action 都是新的 val
        return action

    actions_good = [make_action(i) for i in range(3)]
    print(f"  工厂修复: {[a() for a in actions_good]}")  # [0, 1, 2]

    # 修复 B：默认参数（见 02_lambda.py）
    actions_good2 = [(lambda i=i: i) for i in range(3)]
    print(f"  默认参数修复: {[a() for a in actions_good2]}")  # [0, 1, 2]


# ---------------------------------------------------------------------------
# ⑥ 闭包 vs 类
# ---------------------------------------------------------------------------

class Counter:
    """用类实现计数器——状态多时，类更清晰"""

    def __init__(self, start: int = 0):
        self._count = start

    def increment(self):
        self._count += 1
        return self._count

    def reset(self):
        self._count = 0

    @property
    def value(self):
        return self._count


def make_counter_closure(start: int = 0):
    """用闭包实现计数器——状态少时，闭包更轻量"""
    count = start
    def inc():
        nonlocal count
        count += 1
        return count
    def reset():
        nonlocal count
        count = 0
    return inc, reset


def demo06_closure_vs_class():
    """⑥ 闭包 vs 类：各自适合的场景"""
    print("\n⑥ 闭包 vs 类")

    # 闭包：适合状态简单、只需要一两个方法
    inc, reset = make_counter_closure()
    print(f"  闭包计数器: {inc()} {inc()} {inc()}")
    reset()
    print(f"  reset 后: {inc()}")

    # 类：状态多、需要继承、需要 repr/序列化时更合适
    c = Counter(10)
    print(f"  类计数器: {c.increment()} {c.increment()}")
    print(f"  类计数器 value 属性: {c.value}")


def main():
    demo04_factory()
    demo05_loop_trap()
    demo06_closure_vs_class()


if __name__ == "__main__":
    main()
