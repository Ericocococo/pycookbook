"""functools.singledispatch 进阶 —— singledispatchmethod 与 dispatch 查询

Python 3.12。
运行: python singledispatch_method.py（也可由 05_singledispatch.py 顺序调用）

复用 singledispatch_basics.py 中的泛函数 process。

演示：
  ③ singledispatchmethod：用于类方法
  ④ dispatch()：手动查询分发函数
"""

import functools

from singledispatch_basics import process


# ---------------------------------------------------------------------------
# ③ singledispatchmethod（类方法版本）
# ---------------------------------------------------------------------------

class Formatter:
    """用 singledispatchmethod 根据参数类型格式化输出"""

    @functools.singledispatchmethod
    def format(self, arg) -> str:
        return f"[未知类型 {type(arg).__name__}] {arg}"

    @format.register(int)
    def _(self, arg: int) -> str:
        return f"[整数] {arg:,}"

    @format.register(float)
    def _(self, arg: float) -> str:
        return f"[浮点] {arg:.2f}"

    @format.register(str)
    def _(self, arg: str) -> str:
        return f"[字符串] {arg!r}"

    @format.register(list)
    @format.register(tuple)
    def _(self, arg) -> str:
        items = ", ".join(str(x) for x in arg)
        return f"[序列({len(arg)})] [{items}]"


def demo03_method():
    """③ singledispatchmethod：类方法版"""
    print("\n③ singledispatchmethod")

    fmt = Formatter()
    for val in [1000000, 3.14159, "world", [1, 2, 3], (4, 5), {"key": "val"}]:
        print(f"  format({val!r:25}) = {fmt.format(val)}")


# ---------------------------------------------------------------------------
# ④ dispatch() 手动查询
# ---------------------------------------------------------------------------

def demo04_dispatch_query():
    """④ dispatch(type) 手动查询会分发到哪个实现"""
    print("\n④ dispatch() 查询分发函数")

    for t in [int, float, str, list, dict, bool]:
        impl = process.dispatch(t)
        print(f"  process.dispatch({t.__name__:8s}) = {impl.__qualname__}")


def main():
    """顺序运行本阶段全部 demo"""
    demo03_method()
    demo04_dispatch_query()


if __name__ == "__main__":
    main()
