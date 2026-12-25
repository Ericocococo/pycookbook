# coding=utf-8
"""策略上下文 — init/handlebar 模式使用的 BarContext。

ntrade 对应: NtBarContext（_context.py）。
被 dual_mode_adapter.py 导入，不单独运行。
"""

# ============================================================
# 简化的策略上下文 — init/handlebar 模式用
# ============================================================

class BarContext:
    """策略上下文 — 传入 init/handlebar 的参数。

    ntrade 对应: NtBarContext（_context.py）

    用户在 init(ctx) 中设置 ctx.symbol / ctx.cash 等参数，
    在 handlebar(ctx) 中通过 ctx.buy() / ctx.sell() 下单。
    """

    def __init__(self):
        self.symbol = ""
        self.cash = 100_000
        self.position = 0
        self.bar_index = 0

    def buy(self, symbol, volume):
        print(f"    [Context] 买入 {symbol} x {volume}")
        self.position += volume

    def sell(self, symbol, volume):
        print(f"    [Context] 卖出 {symbol} x {volume}")
        self.position -= volume
