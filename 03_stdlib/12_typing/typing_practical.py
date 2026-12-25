"""typing 实战 —— TypedDict 校验与递归类型别名

Python 3.12。
运行: python typing_practical.py
（由 04_guards_overload.py 按顺序调用；也可单独运行）
类型检查: pyright typing_practical.py

演示：
  ④ 实战：TypeGuard + TypedDict 校验外部 dict 结构
  ⑤ 递归类型别名：JSON = dict[str, JSON] | list[JSON] | ...
"""
from __future__ import annotations

from typing import TypeAlias


JSON: TypeAlias = dict[str, "JSON"] | list["JSON"] | str | int | float | bool | None


# ---------------------------------------------------------------------------
# ④ TypedDict + TypeGuard 实战
# ---------------------------------------------------------------------------

def demo04_typeddict_guard():
    """④ 校验外部 JSON 的结构，通过后自动收窄为 TypedDict"""
    print("\n④ TypedDict + TypeGuard 实战")

    from typing import TypeGuard, TypedDict

    class User(TypedDict):
        name: str
        age: int
        email: str

    def is_user(d: dict[str, object]) -> TypeGuard[User]:
        required = {"name", "age", "email"}
        if not required.issubset(d.keys()):
            return False
        return isinstance(d["name"], str) and isinstance(d["age"], int) and isinstance(d["email"], str)

    data: list[dict[str, object]] = [
        {"name": "Alice", "age": 30, "email": "alice@example.com"},
        {"name": "Bob", "age": "unknown", "email": "bob@test.com"},
        {"name": "Charlie", "age": 25, "email": "charlie@test.com"},
    ]

    valid: list[User] = [d for d in data if is_user(d)]
    print(f"  通过校验: {len(valid)} 条")
    for u in valid:
        print(f"    {u['name']}, {u['age']} 岁")


# ---------------------------------------------------------------------------
# ⑤ 递归类型别名
# ---------------------------------------------------------------------------

def demo05_recursive_types():
    """⑤ JSON = dict[str, JSON] | list[JSON] | ... 类型引用自身"""
    print("\n⑤ 递归类型别名 (JSON)")

    def stringify(data: JSON) -> str:
        if data is None:
            return "null"
        if isinstance(data, bool):
            return "true" if data else "false"
        if isinstance(data, (int, float)):
            return str(data)
        if isinstance(data, str):
            return f'"{data}"'
        if isinstance(data, list):
            return "[" + ", ".join(stringify(i) for i in data) + "]"
        if isinstance(data, dict):
            items = ", ".join(f'"{k}": {stringify(v)}' for k, v in data.items())
            return "{" + items + "}"
        return "?"

    sample: JSON = {"name": "Alice", "scores": [95, 87], "active": True}
    print(f"  {stringify(sample)}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_typeddict_guard()
    demo05_recursive_types()


if __name__ == "__main__":
    main()
