"""LSP 枚举值参考 —— 补全类型 kind 与诊断级别 severity

内部模块，不单独运行；由 lsp_messages.py 导入参考。
"""

# ──────────────────────────────────────────
# 枚举值参考
# ──────────────────────────────────────────

# 补全类型（kind）
COMPLETION_KIND = {
    1: "Text",
    2: "Method",
    3: "Function",
    4: "Constructor",
    5: "Field",
    6: "Variable",
    7: "Class",
    8: "Interface",
    9: "Module",
    10: "Property",
    11: "Unit",
    12: "Value",
    13: "Enum",
    14: "Keyword",
    15: "Snippet",
    17: "Color",
    18: "File",
    19: "Reference",
    21: "Operator",
}

# 诊断严重级别（severity）
SEVERITY = {
    1: "Error",
    2: "Warning",
    3: "Information",
    4: "Hint",
}
