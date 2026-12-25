"""typing 结构子类型 —— Protocol 与标准库泛型接口

Python 3.12。
运行: python typing_protocol.py
（由 03_generics_protocol.py 按顺序调用；也可单独运行）
类型检查: pyright typing_protocol.py

演示：
  ⑤ Protocol：按结构匹配，不需要显式继承（鸭子类型）
  ⑥ 标准库 Protocol：Sequence、Iterable、Callable
  ⑦ Iterator[T]：标注生成器的 yield 类型
"""
from typing import Iterator, Sequence


# ---------------------------------------------------------------------------
# ⑤ Protocol
# ---------------------------------------------------------------------------

def demo05_protocol():
    """⑤ Protocol 类不需要继承，实现了相同方法签名就算满足"""
    print("\n⑤ Protocol 结构子类型")

    from typing import Protocol

    class Drawable(Protocol):
        def draw(self) -> str: ...

    class Circle:
        def draw(self) -> str:
            return "⭕ 画一个圆"

    class Square:
        def draw(self) -> str:
            return "⬛ 画一个正方形"

    def render(things: list[Drawable]):
        for t in things:
            print(f"  {t.draw()}")

    render([Circle(), Square()])


# ---------------------------------------------------------------------------
# ⑥ 标准库 Protocol
# ---------------------------------------------------------------------------

def demo06_builtin_protocol():
    """⑥ Sequence[str] 接受 list、tuple 等任何序列，比 list[str] 更灵活"""
    print("\n⑥ 标准库 Protocol")

    def process(items: Sequence[str]) -> str:
        return ", ".join(items)

    print(f"  传 tuple: {process(('a', 'b', 'c'))}")
    print(f"  传 list:  {process(['x', 'y'])}")


# ---------------------------------------------------------------------------
# ⑦ Iterator[T]
# ---------------------------------------------------------------------------

def demo07_iterator():
    """⑦ -> Iterator[int] 标注 yield 类型，for 循环知道每个元素是 int"""
    print("\n⑦ Iterator[T] 泛型")

    def count_up_to(n: int) -> Iterator[int]:
        for i in range(n):
            yield i

    print(f"  count_up_to(5): {list(count_up_to(5))}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo05_protocol()
    demo06_builtin_protocol()
    demo07_iterator()


if __name__ == "__main__":
    main()
