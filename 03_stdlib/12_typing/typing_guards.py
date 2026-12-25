"""typing 类型守卫与重载 —— TypeGuard / TypeIs / Overload

Python 3.12。
运行: python typing_guards.py
（由 04_guards_overload.py 按顺序调用；也可单独运行）
类型检查: pyright typing_guards.py

演示：
  ① TypeGuard：自定义类型守卫，返回 True 时自动收窄类型
  ② TypeIs（3.13+）：比 TypeGuard 更强，False 分支也排除类型
  ③ Overload：同一个函数根据参数类型返回不同的精确类型
"""
from typing import overload


# ---------------------------------------------------------------------------
# ① TypeGuard
# ---------------------------------------------------------------------------

def demo01_typeguard():
    """① -> TypeGuard[str] 自定义守卫，isinstance 不够用时自己做判断"""
    print("① TypeGuard 自定义类型守卫")

    from typing import TypeGuard

    def is_str(val: object) -> TypeGuard[str]:
        return isinstance(val, str)

    values: list[object] = ["hello", 42, "world", True]

    for v in values:
        if is_str(v):
            print(f"  字符串: {v.upper()}, 长度={len(v)}")
        else:
            print(f"  非字符串: {type(v).__name__}")


# ---------------------------------------------------------------------------
# ② TypeIs
# ---------------------------------------------------------------------------

def demo02_typeis():
    """② TypeIs 比 TypeGuard 更强：False 分支也能排除已判定的类型"""
    print("\n② TypeIs (Python 3.13+)")

    class Dog:
        def bark(self) -> str:
            return "汪汪!"

    class Cat:
        def meow(self) -> str:
            return "喵~"

    pets: list[Dog | Cat] = [Dog(), Cat(), Dog()]

    for pet in pets:
        if isinstance(pet, Dog):
            print(f"  {pet.bark()}")
        else:
            print(f"  {pet.meow()}")


# ---------------------------------------------------------------------------
# ③ Overload
# ---------------------------------------------------------------------------

def demo03_overload():
    """③ @overload 多个签名 + 一个实现，Pyright 精确匹配返回类型"""
    print("\n③ Overload 函数重载")

    @overload
    def double(value: int) -> int: ...

    @overload
    def double(value: str) -> str: ...

    @overload
    def double(value: list[int]) -> list[int]: ...

    def double(value: int | str | list[int]) -> int | str | list[int]:
        if isinstance(value, int):
            return value * 2
        elif isinstance(value, str):
            return value * 2
        else:
            return [x * 2 for x in value]

    n = double(21)
    s = double("ha")
    lst = double([1, 2, 3])

    print(f"  double(21):      {n} ({type(n).__name__})")
    print(f"  double('ha'):    '{s}' ({type(s).__name__})")
    print(f"  double([1,2,3]): {lst} ({type(lst).__name__})")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_typeguard()
    demo02_typeis()
    demo03_overload()


if __name__ == "__main__":
    main()
