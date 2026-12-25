"""类装饰器阶段 1 —— 用类实现装饰器

Python 3.12。
运行: python class_decorator_basics.py
（由 06_class_decorator.py 按顺序调用；也可单独运行）

演示：
  ① 类实现装饰器（无参）
  ② 类实现带参装饰器
  ③ 类装饰器 vs 函数装饰器的区别（__get__ / 方法绑定问题）
"""

import functools


# ---------------------------------------------------------------------------
# ① 类实现装饰器（无参）
# ---------------------------------------------------------------------------

class CallCounter:
    """记录函数被调用次数的装饰器（类实现）"""

    def __init__(self, func):
        functools.update_wrapper(self, func)  # 等价于 @wraps，复制元信息
        self.func = func
        self.count = 0

    def __call__(self, *args, **kwargs):
        self.count += 1
        print(f"  [{self.func.__name__}] 第 {self.count} 次调用")
        return self.func(*args, **kwargs)


@CallCounter
def greet(name: str) -> str:
    return f"你好，{name}！"


def demo01_class_as_decorator():
    """① 类实现无参装饰器"""
    print("① 类实现无参装饰器")
    print(f"  {greet('Alice')}")
    print(f"  {greet('Bob')}")
    print(f"  {greet('Carol')}")
    print(f"  greet 被调用了 {greet.count} 次")    # 类实例有 .count 属性！


# ---------------------------------------------------------------------------
# ② 类实现带参装饰器
# ---------------------------------------------------------------------------

class RateLimit:
    """限速装饰器：每秒最多调用 N 次（简化版，不精确计时）"""

    def __init__(self, max_calls: int):
        self.max_calls = max_calls
        self._calls_this_second = 0

    def __call__(self, func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            self._calls_this_second += 1
            if self._calls_this_second > self.max_calls:
                raise RuntimeError(
                    f"{func.__name__} 超过速率限制 "
                    f"（{self._calls_this_second}/{self.max_calls}）"
                )
            return func(*args, **kwargs)
        return wrapper


@RateLimit(max_calls=2)
def api_call(endpoint: str) -> str:
    return f"响应: {endpoint}"


def demo02_class_with_args():
    """② 类实现带参装饰器"""
    print("\n② 类实现带参装饰器（限速）")
    for i in range(4):
        try:
            result = api_call(f"/api/v{i}")
            print(f"  {result}")
        except RuntimeError as e:
            print(f"  被限速: {e}")


# ---------------------------------------------------------------------------
# ③ 方法绑定问题（类装饰器 vs 函数装饰器）
# ---------------------------------------------------------------------------

class TraceClass:
    """用于装饰类方法的装饰器类——需要实现 __get__ 才能正确绑定 self"""

    def __init__(self, func):
        functools.update_wrapper(self, func)
        self.func = func

    def __call__(self, *args, **kwargs):
        print(f"  [trace] {self.func.__name__} 被调用")
        return self.func(*args, **kwargs)

    def __get__(self, obj, objtype=None):
        # 实现描述符协议，使 self 能正确绑定到实例方法
        if obj is None:
            return self
        return functools.partial(self, obj)


class MyService:
    @TraceClass
    def process(self, data: str) -> str:
        return data.upper()


def demo03_method_binding():
    """③ 类装饰器装饰实例方法：需要 __get__ 支持描述符协议"""
    print("\n③ 类装饰器 + 实例方法")
    svc = MyService()
    result = svc.process("hello")
    print(f"  结果: {result}")


def main():
    demo01_class_as_decorator()
    demo02_class_with_args()
    demo03_method_binding()


if __name__ == "__main__":
    main()
