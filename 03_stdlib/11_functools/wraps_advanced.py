"""functools.wraps 进阶 —— __wrapped__、update_wrapper 与 inspect.signature

Python 3.12。
运行: python wraps_advanced.py（也可由 02_wraps.py 顺序调用）

演示：
  ④ __wrapped__：透过装饰器访问原函数
  ⑤ update_wrapper：手动等价写法（用于类装饰器）
  ⑥ 实际场景：inspect.signature 与 @wraps 的配合
"""

import functools
import inspect


# ---------------------------------------------------------------------------
# ④ __wrapped__：透过装饰器访问原函数
# ---------------------------------------------------------------------------

def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        import time
        t = time.perf_counter()
        r = func(*args, **kwargs)
        print(f"  [{func.__name__}] {(time.perf_counter()-t)*1000:.3f} ms")
        return r
    return wrapper


@timer
def compute(n: int) -> int:
    """计算 1..n 的平方和"""
    return sum(i * i for i in range(n))


def demo04_wrapped():
    """④ __wrapped__：访问装饰器链下面的原函数"""
    print("\n④ __wrapped__ 访问原函数")

    # 正常调用（经过装饰器）
    result = compute(1000)
    print(f"  compute(1000) = {result}")

    # 通过 __wrapped__ 绕过装饰器（测试时有用）
    raw = compute.__wrapped__(1000)
    print(f"  compute.__wrapped__(1000) = {raw}（无计时）")

    # inspect.unwrap 可以解开多层装饰器
    original = inspect.unwrap(compute)
    print(f"  inspect.unwrap(compute).__name__ = {original.__name__!r}")


# ---------------------------------------------------------------------------
# ⑤ update_wrapper：类装饰器中的等价写法
# ---------------------------------------------------------------------------

class LogDecorator:
    """类实现的装饰器，用 update_wrapper 代替 @wraps"""

    def __init__(self, func):
        # update_wrapper 等价于在函数装饰器里用 @wraps
        functools.update_wrapper(self, func)
        self.func = func
        self.call_count = 0

    def __call__(self, *args, **kwargs):
        self.call_count += 1
        print(f"  [LogDeco] #{self.call_count} 调用 {self.func.__name__}")
        return self.func(*args, **kwargs)

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return functools.partial(self, obj)


@LogDecorator
def divide(a: float, b: float) -> float:
    """安全除法"""
    return a / b if b != 0 else float("inf")


def demo05_update_wrapper():
    """⑤ update_wrapper 用于类装饰器"""
    print("\n⑤ update_wrapper（类装饰器）")

    print(f"  divide.__name__ = {divide.__name__!r}")    # 'divide' ✓
    print(f"  divide.__doc__  = {divide.__doc__!r}")     # 原 docstring ✓
    print(f"  divide(10, 3)  = {divide(10, 3):.4f}")
    print(f"  divide(5, 0)   = {divide(5, 0)}")
    print(f"  调用次数: {divide.call_count}")


# ---------------------------------------------------------------------------
# ⑥ inspect.signature 与 @wraps
# ---------------------------------------------------------------------------

def demo06_signature():
    """⑥ @wraps 让 inspect.signature 能正确显示原函数签名"""
    print("\n⑥ inspect.signature 与 @wraps")

    def validate_args(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper

    @validate_args
    def create_user(name: str, age: int, role: str = "user") -> dict:
        """创建新用户"""
        return {"name": name, "age": age, "role": role}

    # 有 @wraps，signature 指向原函数
    sig = inspect.signature(create_user)
    print(f"  signature: {sig}")
    for name, param in sig.parameters.items():
        print(f"    {name}: default={param.default!r}, annotation={param.annotation}")

    # help() 也正常工作
    print(f"\n  help(create_user).__doc__ = {create_user.__doc__!r}")


def main():
    """顺序运行本阶段全部 demo"""
    demo04_wrapped()
    demo05_update_wrapper()
    demo06_signature()


if __name__ == "__main__":
    main()
