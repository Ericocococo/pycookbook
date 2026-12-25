"""桥接服务注入的自定义补全项

内部模块，不单独运行；由 bridge_server.py 在补全响应中追加。
"""

# ──────────────────────────────────────────
# 自定义补全项
# ──────────────────────────────────────────
CUSTOM_COMPLETIONS = [
    {
        "label": "query_stock",
        "kind": 3,
        "sortText": "00.0000.query_stock",
        "detail": "(code: str, start: str, end: str) -> DataFrame",
        "documentation": {
            "kind": "markdown",
            "value": "查询股票行情数据\n\n```python\ndf = query_stock('000001', '2024-01-01', '2024-12-31')\n```",
        },
    },
    {
        "label": "calc_ma",
        "kind": 3,
        "sortText": "00.0000.calc_ma",
        "detail": "(df: DataFrame, window: int = 20) -> Series",
        "documentation": {
            "kind": "markdown",
            "value": "计算移动平均线\n\n```python\nma20 = calc_ma(df, window=20)\n```",
        },
    },
]
