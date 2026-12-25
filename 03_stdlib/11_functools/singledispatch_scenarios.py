"""functools.singledispatch 实战 —— JSON 序列化扩展与替代 isinstance 链

Python 3.12。
运行: python singledispatch_scenarios.py（也可由 05_singledispatch.py 顺序调用）

演示：
  ⑤ 实际场景 A：JSON 序列化自定义类型
  ⑥ 实际场景 B：通用处理器（替代 isinstance 链）
"""

import functools
import json
from datetime import date, datetime
from decimal import Decimal


# ---------------------------------------------------------------------------
# ⑤ 实际场景 A：JSON 序列化扩展
# ---------------------------------------------------------------------------

@functools.singledispatch
def to_json_serializable(obj):
    """把不能直接 JSON 序列化的对象转成可序列化的形式"""
    raise TypeError(f"对象 {type(obj).__name__} 不支持 JSON 序列化")


@to_json_serializable.register(datetime)
def _(obj: datetime):
    return obj.isoformat()


@to_json_serializable.register(date)
def _(obj: date):
    return obj.isoformat()


@to_json_serializable.register(Decimal)
def _(obj: Decimal):
    return float(obj)


@to_json_serializable.register(set)
@to_json_serializable.register(frozenset)
def _(obj):
    return sorted(obj)                   # 转成有序列表


def custom_json_dump(data) -> str:
    """支持 datetime/Decimal/set 的 JSON 序列化"""
    def default(obj):
        return to_json_serializable(obj)
    return json.dumps(data, default=default, ensure_ascii=False, indent=2)


def demo05_json_serializer():
    """⑤ 实际场景：扩展 JSON 序列化"""
    print("\n⑤ JSON 序列化扩展")

    data = {
        "name": "Alice",
        "created_at": datetime(2024, 1, 15, 10, 30),
        "birthday": date(1990, 5, 20),
        "balance": Decimal("1234.56"),
        "tags": {"python", "dev", "open-source"},
    }

    print(custom_json_dump(data))


# ---------------------------------------------------------------------------
# ⑥ 实际场景 B：替代 isinstance 链
# ---------------------------------------------------------------------------

def demo06_replace_isinstance():
    """⑥ singledispatch 替代长 isinstance 链"""
    print("\n⑥ 替代 isinstance 链")

    # 传统写法（丑陋，难扩展）
    def render_bad(widget) -> str:
        if isinstance(widget, dict) and widget.get("type") == "button":
            return f"<button>{widget['label']}</button>"
        elif isinstance(widget, dict) and widget.get("type") == "input":
            return f"<input placeholder='{widget.get('placeholder', '')}' />"
        elif isinstance(widget, str):
            return f"<span>{widget}</span>"
        elif isinstance(widget, list):
            return "<div>" + "".join(render_bad(w) for w in widget) + "</div>"
        return ""

    # singledispatch 写法（易扩展，类型清晰）
    @functools.singledispatch
    def render(widget) -> str:
        return ""

    @render.register(str)
    def _(widget: str) -> str:
        return f"<span>{widget}</span>"

    @render.register(list)
    def _(widget: list) -> str:
        return "<div>" + "".join(render(w) for w in widget) + "</div>"

    # 注意：dict 按不同 type 字段区分时 singledispatch 不太合适
    # 这时候应用策略模式（字典分发）而不是 singledispatch

    widgets = ["标题文字", ["项目A", "项目B", "项目C"]]
    for w in widgets:
        print(f"  render({w!r:30}) = {render(w)}")


def main():
    """顺序运行本阶段全部 demo"""
    demo05_json_serializer()
    demo06_replace_isinstance()


if __name__ == "__main__":
    main()
