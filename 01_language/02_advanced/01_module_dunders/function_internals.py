"""dunder 属性 —— 函数/方法级（内部结构与环境）：__code__ / __closure__ / __globals__ / __module__

Python 3.12。运行: python function_internals.py
入口 03_function.py 按原顺序调用本模块 main()。

演示：
  ⑤ __code__：字节码对象，内含 co_varnames / co_argcount 等
  ⑥ __closure__：闭包捕获的自由变量
  ⑦ __globals__ / __module__ / __dict__：函数的环境信息
"""


# ---------------------------------------------------------------------------
# ⑤ __code__
# ---------------------------------------------------------------------------

def demo05_code():
    """⑤ __code__ 是字节码对象，可查参数名/参数个数/行号等"""
    print("\n⑤ __code__")

    def calc(a: int, b: int, c: int = 0) -> int:
        return a + b + c

    code = calc.__code__
    print(f"  co_varnames = {code.co_varnames}    # 全部局部变量名")
    print(f"  co_argcount = {code.co_argcount}    # 位置参数个数(不含 *args)")
    print(f"  co_kwonlyargcount = {code.co_kwonlyargcount}  # keyword-only 参数个数")
    print(f"  co_filename = {code.co_filename}     # 定义该函数的源文件")
    print(f"  co_firstlineno = {code.co_firstlineno}  # 函数的起始行号")
    print(f"  co_consts = {code.co_consts}        # 函数内的常量元组")


# ---------------------------------------------------------------------------
# ⑥ __closure__
# ---------------------------------------------------------------------------

def demo06_closure():
    """⑥ __closure__ 是闭包捕获的外部变量元组，每个元素是一个 cell"""
    print("\n⑥ __closure__")

    def make_multiplier(factor: int):
        def multiply(x: int) -> int:
            return x * factor         # factor 是闭包捕获的自由变量
        return multiply

    double = make_multiplier(2)
    triple = make_multiplier(3)

    print(f"  double(5)  = {double(5)}")
    print(f"  triple(5)  = {triple(5)}")
    print(f"  double.__closure__[0].cell_contents = {double.__closure__[0].cell_contents}  # factor=2")
    print(f"  triple.__closure__[0].cell_contents = {triple.__closure__[0].cell_contents}  # factor=3")

    # 普通函数（非闭包）__closure__ 为 None
    def plain(x): return x + 1
    print(f"  plain.__closure__ = {plain.__closure__}")


# ---------------------------------------------------------------------------
# ⑦ __globals__ / __module__ / __dict__
# ---------------------------------------------------------------------------

def demo07_env():
    """⑦ __globals__ / __module__ / __dict__ —— 函数的环境信息"""
    print("\n⑦ 函数环境")

    def demo_func():
        pass

    # 入口调用时函数物理上定义在阶段模块；固定模块名，保持入口脚本直接运行时的演示输出
    demo_func.__module__ = "__main__"

    # __module__ 表示函数定义在哪个模块
    print(f"  demo_func.__module__ = {demo_func.__module__!r}")

    # __globals__ 是定义该函数的模块的全局命名空间（就是模块的 __dict__）
    print(f"  '__name__' in demo_func.__globals__: {'__name__' in demo_func.__globals__}")

    # 函数也可以挂自定义属性（很少用）
    demo_func.custom_attr = 42
    print(f"  demo_func.custom_attr = {demo_func.custom_attr}")


def main():
    demo05_code()
    demo06_closure()
    demo07_env()


if __name__ == "__main__":
    main()
