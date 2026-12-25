"""dunder 属性 —— 类级（基础）：__init__ / __new__ / __del__ / __repr__ / __str__

Python 3.12。运行: python class_basics.py
入口 02_class.py 按原顺序调用本模块 main()。

演示：
  ① 生命周期：__init__ / __new__ / __del__
  ② 字符串：  __repr__ / __str__
"""

import dataclasses


# ---------------------------------------------------------------------------
# ① __init__ / __new__ / __del__
# ---------------------------------------------------------------------------

def demo01_lifecycle():
    """① __init__ / __new__ / __del__ —— 实例的出生到死亡"""
    print("① 生命周期")

    class Lifecycle:
        def __new__(cls, name: str):
            """__new__ 创建实例（在 __init__ 之前），很少需要覆盖"""
            print("  __new__ 被调用")
            return super().__new__(cls)

        def __init__(self, name: str):
            """__init__ 初始化实例属性，最常用的 dunder"""
            self.name = name
            print(f"  __init__ 被调用: name={name!r}")

        def __del__(self):
            """__del__ 在对象被垃圾回收时调用，不保证立即执行"""
            print(f"  __del__ 被调用: name={self.name!r}")

    obj = Lifecycle("Alice")
    del obj                     # 显式删除 → 触发 __del__
    print("  退出 demo01 后 Python 可能还会触发更多 __del__")


# ---------------------------------------------------------------------------
# ② __repr__ / __str__
# ---------------------------------------------------------------------------

def demo02_string():
    """② __repr__ 给开发者看，__str__ 给用户看"""
    print("\n② 字符串表示")

    class Point:
        def __init__(self, x: int, y: int):
            self.x, self.y = x, y

        def __repr__(self):
            """开发者看到的样子——eval(repr(obj)) 应能重建对象"""
            return f"Point(x={self.x}, y={self.y})"

        def __str__(self):
            """用户看到的样子——print(obj) 或 str(obj) 时调用"""
            return f"({self.x}, {self.y})"

    p = Point(3, 4)
    print(f"  repr(p): {repr(p)}           # 给开发者")
    print(f"  str(p):  {p}                 # 给用户")

    # dataclass 自动生成 __repr__ / __eq__
    @dataclasses.dataclass
    class Vec:
        x: int
        y: int

    v = Vec(3, 4)
    print(f"  dataclass repr: {v}          # 自动生成")


def main():
    demo01_lifecycle()
    demo02_string()


if __name__ == "__main__":
    main()
