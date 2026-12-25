"""补全排序 —— typing 符号和 dunder 排到末尾

内部模块，不单独运行；由 bridge_server.py 调用。
"""

# ──────────────────────────────────────────
# 补全排序——typing 符号和 dunder 排到末尾
# ──────────────────────────────────────────
_DEMOTE_NAMES = frozenset({
    'annotations', 'Any', 'Callable', 'ClassVar', 'Dict', 'Final',
    'Generic', 'List', 'Literal', 'Optional', 'Protocol', 'Set',
    'Tuple', 'Type', 'TypeVar', 'Union', 'TYPE_CHECKING', 'TypedDict',
    'runtime_checkable', 'overload', 'cast', 'no_type_check',
})


def _reorder_completions(data: dict) -> None:
    """把 typing 导入和 dunder 属性排到补全列表末尾"""
    if "result" not in data or not isinstance(data.get("result"), dict):
        return
    items = data["result"].get("items")
    if not items:
        return
    for item in items:
        label = item.get("label", "")
        if label in _DEMOTE_NAMES or label.startswith("_"):
            item["sortText"] = "zz" + item.get("sortText", label)
