"""无参装饰器阶段 2 —— 日志与重试

Python 3.12。
运行: python decorator_practical.py
（由 04_decorator.py 按顺序调用；也可单独运行）

演示：
  ④ 实用 demo B：日志
  ⑤ 实用 demo C：重试（含异常处理）
"""

import functools


# ---------------------------------------------------------------------------
# ④ 日志
# ---------------------------------------------------------------------------

def log_call(func):
    """日志装饰器：记录调用参数和返回值"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        args_repr = [repr(a) for a in args]
        kwargs_repr = [f"{k}={v!r}" for k, v in kwargs.items()]
        signature = ", ".join(args_repr + kwargs_repr)
        print(f"  → 调用 {func.__name__}({signature})")
        result = func(*args, **kwargs)
        print(f"  ← {func.__name__} 返回 {result!r}")
        return result
    return wrapper


@log_call
def divide(a: float, b: float) -> float:
    """除法"""
    return a / b


@log_call
def greet_user(name: str, formal: bool = False) -> str:
    prefix = "您好" if formal else "嗨"
    return f"{prefix}，{name}！"


def demo04_logging():
    """④ 日志装饰器"""
    print("\n④ 日志装饰器")
    divide(10, 3)
    greet_user("Alice", formal=True)


# ---------------------------------------------------------------------------
# ⑤ 重试
# ---------------------------------------------------------------------------

def retry(func):
    """重试装饰器：失败时最多重试 3 次（固定次数版；带参数版见 05_decorator_args.py）"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        for attempt in range(1, 4):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                print(f"  [{func.__name__}] 第 {attempt} 次失败: {e}")
                if attempt == 3:
                    raise
    return wrapper


import random
_call_count = 0

@retry
def flaky_api() -> str:
    """模拟不稳定的 API，前两次必失败"""
    global _call_count
    _call_count += 1
    if _call_count < 3:
        raise ConnectionError("网络超时")
    return "成功响应"


def demo05_retry():
    """⑤ 重试装饰器"""
    print("\n⑤ 重试装饰器")
    global _call_count
    _call_count = 0
    result = flaky_api()
    print(f"  最终结果: {result!r}")


def main():
    demo04_logging()
    demo05_retry()


if __name__ == "__main__":
    main()
