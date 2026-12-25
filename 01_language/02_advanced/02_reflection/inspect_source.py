"""反射 —— inspect 模块（源码与谓词）：getsource / 类型判断谓词

标准库。Python 3.12。运行: python inspect_source.py
入口 04_inspect.py 按原顺序调用本模块 main()。
示例类/函数 Circle / greet 定义在 inspect_members.py。

演示：
  ③ getsource() / getsourcelines()：读取源代码
  ④ 类型判断谓词：isfunction / isclass / ismethod / isbuiltin
"""
import inspect

from inspect_members import Circle, greet


# ---------------------------------------------------------------------------
# ③ getsource()
# ---------------------------------------------------------------------------

def demo03_getsource():
    """③ getsource()：读取源代码

    inspect.getsource(obj) 返回对象（函数/类/模块/方法）的源代码字符串。
    inspect.getsourcelines(obj) 返回 (lines, start_lineno) 元组。
    inspect.getfile(obj) 返回定义所在的文件路径。

    注意：只对有源文件的对象有效（内置函数、C 扩展不行）。
    """
    print("\n③ getsource()")

    # 获取函数源码
    src = inspect.getsource(greet)
    print("  greet 函数源码:")
    for line in src.splitlines():
        print("   ", line)

    # 源码行号
    lines, start = inspect.getsourcelines(Circle.area)
    print(f"\n  Circle.area 从第 {start} 行开始，共 {len(lines)} 行")

    # 文件路径
    try:
        file = inspect.getfile(Circle)
        print("  定义文件:", file)
    except TypeError as e:
        print("  无源文件:", e)


# ---------------------------------------------------------------------------
# ④ 类型判断谓词
# ---------------------------------------------------------------------------

def demo04_predicates():
    """④ inspect 的类型判断谓词

    inspect 提供一批 isXxx 函数，比 isinstance(obj, types.FunctionType) 更语义化：
      isfunction(obj)    普通函数（def 定义，非 lambda 非方法）
      ismethod(obj)      绑定方法（实例.方法）
      isclass(obj)       类
      isbuiltin(obj)     内置函数（len/print 等）
      ismodule(obj)      模块
      isgeneratorfunction(obj)  生成器函数
      iscoroutinefunction(obj)  async def 函数
    """
    print("\n④ 类型判断谓词")

    import math

    async def async_fn(): pass
    def gen_fn(): yield 1
    def plain_fn(): pass
    c = Circle(3)

    tests = [
        ("普通函数", plain_fn),
        ("lambda", lambda: None),
        ("生成器函数", gen_fn),
        ("async 函数", async_fn),
        ("实例方法", c.area),
        ("类", Circle),
        ("内置 len", len),
        ("模块 math", math),
        ("整数 42", 42),
    ]

    header = f"  {'对象':16s} {'isfunction':10s} {'ismethod':10s} {'isclass':8s} {'isbuiltin':10s} {'isgenfunc':10s} {'iscoroutine':11s}"
    print(header)
    for label, obj in tests:
        print(f"  {label:16s} "
              f"{str(inspect.isfunction(obj)):10s}"
              f"{str(inspect.ismethod(obj)):10s}"
              f"{str(inspect.isclass(obj)):8s}"
              f"{str(inspect.isbuiltin(obj)):10s}"
              f"{str(inspect.isgeneratorfunction(obj)):10s}"
              f"{str(inspect.iscoroutinefunction(obj)):11s}")


def main():
    demo03_getsource()
    demo04_predicates()


if __name__ == "__main__":
    main()
