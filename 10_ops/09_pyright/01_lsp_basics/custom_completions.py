"""⑧ 桥接注入的自定义补全项

内部模块，不单独运行；由 bridge_server.py 在补全响应中追加。
"""

# ──────────────────────────────────────────
# 自定义补全项
# ──────────────────────────────────────────
CUSTOM_COMPLETIONS = [
    {"label": "query_stock", "kind": 3, "detail": "(code: str) -> DataFrame",
     "sortText": "00.0000.query_stock"},
    {"label": "calc_ma",     "kind": 3, "detail": "(df: DataFrame, n: int) -> Series",
     "sortText": "00.0000.calc_ma"},
]
