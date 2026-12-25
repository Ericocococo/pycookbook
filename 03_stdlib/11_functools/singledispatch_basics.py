"""functools.singledispatch 基础 —— 注册与多类型分发

Python 3.12。
运行: python singledispatch_basics.py（也可由 05_singledispatch.py 顺序调用）

singledispatch：根据第一个参数的类型，选择不同的函数实现。
类似于静态语言的函数重载，但在运行时根据类型动态分发。

演示：
  ① 基本用法：register + dispatch
  ② 多类型注册：一次注册多个类型
"""

import functools
from datetime import date, datetime
from decimal import Decimal


# ---------------------------------------------------------------------------
# ① 基本用法
# ---------------------------------------------------------------------------

@functools.singledispatch
def process(arg):
    """默认实现：不支持的类型"""
    raise NotImplementedError(f"不支持的类型: {type(arg).__name__}")


@process.register(int)
def _(arg: int) -> str:
    return f"整数: {arg} (二进制: {arg:b})"


@process.register(float)
def _(arg: float) -> str:
    return f"浮点数: {arg:.4f}"


@process.register(str)
def _(arg: str) -> str:
    return f"字符串: {arg!r} (长度 {len(arg)})"


@process.register(list)
def _(arg: list) -> str:
    return f"列表: {len(arg)} 个元素, 首个={(arg[0] if arg else '空')!r}"


def demo01_basic():
    """① singledispatch 基本用法"""
    print("① 基本用法")

    for val in [42, 3.14, "hello", [1, 2, 3]]:
        print(f"  process({val!r:20}) = {process(val)}")

    try:
        process({"key": "value"})
    except NotImplementedError as e:
        print(f"  dict → NotImplementedError: {e}")


# ---------------------------------------------------------------------------
# ② 多类型注册（Python 3.11+：Union 注解）
# ---------------------------------------------------------------------------

@functools.singledispatch
def stringify(value) -> str:
    return str(value)


# 一次 register 多个类型（Python 3.11+）
@stringify.register(int)
@stringify.register(float)
@stringify.register(Decimal)
def _(value) -> str:
    return f"{value:g}"                  # 科学计数法会省略多余的零


@stringify.register(date)
@stringify.register(datetime)
def _(value) -> str:
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return value.strftime("%Y-%m-%d")


@stringify.register(bool)                # 注意：bool 要在 int 之前注册（bool 是 int 的子类）
def _(value: bool) -> str:
    return "是" if value else "否"


def demo02_multi_register():
    """② 多类型 register + 子类优先"""
    print("\n② 多类型注册")

    test_values = [
        42,
        3.14159,
        Decimal("1.2345"),
        True,
        False,
        date(2024, 1, 15),
        datetime(2024, 1, 15, 10, 30, 0),
        "hello",
    ]

    for val in test_values:
        print(f"  stringify({val!r:30}) = {stringify(val)!r}")


def main():
    """顺序运行本阶段全部 demo"""
    demo01_basic()
    demo02_multi_register()


if __name__ == "__main__":
    main()
