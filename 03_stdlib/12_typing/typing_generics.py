"""typing 泛型 —— TypeVar / Generic / Bound

Python 3.12。
运行: python typing_generics.py
（由 03_generics_protocol.py 按顺序调用；也可单独运行）
类型检查: pyright typing_generics.py

演示：
  ① 泛型函数：TypeVar 让参数和返回值类型自动关联
  ② 多 TypeVar：多个独立的泛型参数，各自推断互不干扰
  ③ 泛型类：Generic[T] 让类的所有方法共享同一个类型参数
  ④ Bound TypeVar：限制泛型只能是某类型或其子类
"""
from typing import TypeVar


T = TypeVar("T")
U = TypeVar("U")


# ---------------------------------------------------------------------------
# ① 泛型函数
# ---------------------------------------------------------------------------

def demo01_generic_function():
    """① def first(items: list[T]) -> T | None —— T 自动关联入参类型"""
    print("① 泛型函数")

    def first(items: list[T]) -> T | None:
        return items[0] if items else None

    n = first([1, 2, 3])        # T → int，返回 int | None
    s = first(["a", "b", "c"])  # T → str，返回 str | None

    print(f"  first([1,2,3]):     {n}")
    print(f"  first(['a','b','c']): {s}")


# ---------------------------------------------------------------------------
# ② 多个 TypeVar
# ---------------------------------------------------------------------------

def demo02_multi_typevar():
    """② pair(left: T, right: U) → tuple[T, U]，各自独立推断"""
    print("\n② 多 TypeVar")

    def pair(left: T, right: U) -> tuple[T, U]:
        return (left, right)

    p1 = pair(1, "one")         # tuple[int, str]
    p2 = pair("a", "b")         # tuple[str, str]

    print(f"  pair(1, 'one'): {p1}")
    print(f"  pair('a', 'b'):  {p2}")


# ---------------------------------------------------------------------------
# ③ 泛型类
# ---------------------------------------------------------------------------

def demo03_generic_class():
    """③ class Stack(Generic[T]) —— push 类型不对直接报错"""
    print("\n③ 泛型类")

    from typing import Generic

    class Stack(Generic[T]):
        def __init__(self):
            self._items: list[T] = []

        def push(self, item: T):
            self._items.append(item)

        def pop(self) -> T | None:
            return self._items.pop() if self._items else None

    int_stack = Stack[int]()
    int_stack.push(1)
    int_stack.push(2)
    print(f"  int_stack.pop(): {int_stack.pop()}")

    # int_stack.push("hello")   # ← Pyright 报错：Stack[int] 只接受 int

    str_stack = Stack[str]()
    str_stack.push("hello")
    print(f"  str_stack.pop(): {str_stack.pop()}")


# ---------------------------------------------------------------------------
# ④ Bound TypeVar
# ---------------------------------------------------------------------------

def demo04_bound_typevar():
    """④ TypeVar("T", bound=int | float) —— 只接受数值类型"""
    print("\n④ Bound TypeVar")

    Number = TypeVar("Number", bound=int | float)

    def double(x: Number) -> Number:
        return x * 2          # pyright: ignore[reportReturnType]

    print(f"  double(5):    {double(5)}")
    print(f"  double(3.14): {double(3.14)}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_generic_function()
    demo02_multi_typevar()
    demo03_generic_class()
    demo04_bound_typevar()


if __name__ == "__main__":
    main()
