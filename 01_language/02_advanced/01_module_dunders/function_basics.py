"""dunder 属性 —— 函数/方法级（基础元信息）：__name__ / __qualname__ / __doc__ / 默认值 / 注解

Python 3.12。运行: python function_basics.py
入口 03_function.py 按原顺序调用本模块 main()。

演示：
  ① __name__ / __qualname__：函数名和限定名（含类名）
  ② __doc__：函数的 docstring
  ③ __defaults__ / __kwdefaults__：默认参数值
  ④ __annotations__：类型注解字典
"""


# ---------------------------------------------------------------------------
# ① __name__ / __qualname__
# ---------------------------------------------------------------------------

def demo01_name():
    """① __name__ 是函数名，__qualname__ 包含类名路径"""
    print("① __name__ / __qualname__")

    def outer():
        def inner():
            pass
        return inner

    print(f"  outer.__name__ = {outer.__name__}")
    print(f"  outer.__qualname__ = {outer.__qualname__}")

    f = outer()
    print(f"  inner.__name__ = {f.__name__}            # 只看自己名")
    print(f"  inner.__qualname__ = {f.__qualname__}    # 包含 outer.inner")

    # 类方法的 __qualname__
    class A:
        def method(self): pass

    print(f"  A.method.__qualname__ = {A.method.__qualname__}")  # A.method


# ---------------------------------------------------------------------------
# ② __doc__
# ---------------------------------------------------------------------------

def demo02_doc():
    """② 函数的 docstring，没写则为 None"""
    print("\n② __doc__")

    def documented(x: int) -> str:
        """将整数转为字符串。"""
        return str(x)

    def undocumented(x): pass

    print(f"  documented.__doc__   = {documented.__doc__!r}")
    print(f"  undocumented.__doc__ = {undocumented.__doc__!r}")

    # help() 内部就是读 __doc__
    print("  help() 显示的就是 __doc__ 内容")


# ---------------------------------------------------------------------------
# ③ __defaults__ / __kwdefaults__
# ---------------------------------------------------------------------------

def demo03_defaults():
    """③ __defaults__ 是位置默认参数元组，__kwdefaults__ 是关键字默认参数字典"""
    print("\n③ __defaults__ / __kwdefaults__")

    def greet(name: str, greeting: str = "Hello", *, suffix: str = "!"):
        """name 无默认，greeting 有位置默认，suffix 是 keyword-only 默认"""

    print(f"  greet.__defaults__   = {greet.__defaults__}     # ('Hello',)")
    print(f"  greet.__kwdefaults__ = {greet.__kwdefaults__}   # suffix 的默认值")

    # 无默认参数时 __defaults__ 为 None
    def simple(x): pass
    print(f"  simple.__defaults__ = {simple.__defaults__}")


# ---------------------------------------------------------------------------
# ④ __annotations__
# ---------------------------------------------------------------------------

def demo04_annotations():
    """④ __annotations__ —— 函数的类型注解字典，key 是参数名 + 'return'"""
    print("\n④ __annotations__")

    def process(data: list[int], limit: int = 10) -> bool:
        ...

    print(f"  process.__annotations__ = {process.__annotations__}")

    # 无注解时为空
    def naked(x): pass
    print(f"  naked.__annotations__   = {naked.__annotations__}")


def main():
    demo01_name()
    demo02_doc()
    demo03_defaults()
    demo04_annotations()


if __name__ == "__main__":
    main()
