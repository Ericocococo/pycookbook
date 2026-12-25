"""带参装饰器阶段 1 —— 三层嵌套与带参重试

Python 3.12。
运行: python decorator_args_basics.py
（由 05_decorator_args.py 按顺序调用；也可单独运行）

演示：
  ① 三层嵌套：最基本的带参装饰器
  ② 实用 demo A：带参重试（可配置次数和延迟）
"""

import time
import functools


# ---------------------------------------------------------------------------
# ① 三层嵌套
# ---------------------------------------------------------------------------

def repeat(times: int):
    """重复调用函数 times 次的装饰器"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator


@repeat(3)
def say_hi(name: str):
    print(f"  嗨，{name}！")


def demo01_three_layer():
    """① 三层嵌套：带参装饰器"""
    print("① 三层嵌套")

    say_hi("Alice")

    # 手动等价：
    def hello():
        print("  hello!")
    hello_3x = repeat(3)(hello)         # repeat(3) 返回 decorator，再传入 hello
    hello_3x()


# ---------------------------------------------------------------------------
# ② 带参重试
# ---------------------------------------------------------------------------

def retry(max_attempts: int = 3, delay: float = 0.0,
          exceptions: tuple = (Exception,)):
    """可配置的重试装饰器

    Args:
        max_attempts: 最大尝试次数（含第一次）
        delay:        每次失败后等待秒数
        exceptions:   只重试这些异常类型
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exc = e
                    print(f"  [{func.__name__}] 第 {attempt}/{max_attempts} 次失败: {e}")
                    if attempt < max_attempts and delay > 0:
                        time.sleep(delay)
            raise last_exc
        return wrapper
    return decorator


_call_count = 0

@retry(max_attempts=4, exceptions=(ConnectionError,))
def unstable_request() -> str:
    global _call_count
    _call_count += 1
    if _call_count < 3:
        raise ConnectionError(f"超时（第 {_call_count} 次）")
    return "200 OK"


def demo02_retry():
    """② 带参重试"""
    print("\n② 带参重试")
    global _call_count
    _call_count = 0
    result = unstable_request()
    print(f"  最终结果: {result!r}")


def main():
    demo01_three_layer()
    demo02_retry()


if __name__ == "__main__":
    main()
