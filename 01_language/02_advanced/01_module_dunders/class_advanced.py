"""dunder 属性 —— 类级（其他高频）：__call__ / __enter__ / __slots__ / __class__

Python 3.12。运行: python class_advanced.py
入口 02_class.py 按原顺序调用本模块 main()。

演示：
  ⑤ 其他：__call__ / __enter__ / __slots__ / __class__
"""


# ---------------------------------------------------------------------------
# ⑤ __call__ / __enter__ / __slots__ / __class__
# ---------------------------------------------------------------------------

def demo05_others():
    """⑤ __call__ / __enter__ / __slots__ / __class__ —— 其他高频 dunder"""
    print("\n⑤ 其他高频 dunder")

    # ── __call__：让实例像函数一样调用 ──
    class Multiplier:
        def __init__(self, factor: int):
            self.factor = factor

        def __call__(self, x: int) -> int:
            return self.factor * x

    double = Multiplier(2)
    print(f"  double(5) = {double(5)}        # 实例可调用")

    # ── __enter__ / __exit__：上下文管理器 ──
    class Trace:
        def __enter__(self):
            print("  __enter__: 进入 with 块")
            return self

        def __exit__(self, *args):
            print("  __exit__: 退出 with 块")

    with Trace():
        print("    with 中间")

    # ── __slots__：限制实例属性，节省内存 ──
    class Point2D:
        __slots__ = ("x", "y")           # 只能有 x 和 y，省掉 __dict__
        def __init__(self, x, y): self.x, self.y = x, y

    # 类定义在阶段模块内，固定模块名使 p.__class__ 仍显示入口脚本的 __main__ 前缀
    Point2D.__module__ = "__main__"

    p = Point2D(1, 2)
    print(f"  Point2D(1,2).x = {p.x}      # __slots__ 无 __dict__")

    # ── __class__：实例指向自己的类 ──
    print(f"  实例 __class__ = {p.__class__}")


def main():
    demo05_others()


if __name__ == "__main__":
    main()
