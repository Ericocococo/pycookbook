# coding=utf-8
"""双标的轮动策略 — 按近 3 日涨幅轮动买入最强标的。

被 02_engine_class.py 导入，不单独运行。
"""

from engine_model import BacktestEngine

# ============================================================
# 策略函数 — 通过 engine 获取数据和下单
# ============================================================

def dual_ma_strategy(engine: BacktestEngine):
    """双标的轮动策略：哪个涨得快买哪个。"""
    symbols = ["000001.SZ", "600519.SH"]
    date = engine.get_current_date()

    best_symbol = None
    best_return = -999

    for sym in symbols:
        bars = engine.get_visible_bars(sym)
        if len(bars) < 3:
            continue
        # 近3日涨幅
        ret = (bars[-1]["close"] - bars[-3]["close"]) / bars[-3]["close"]
        if ret > best_return:
            best_return = ret
            best_symbol = sym

    if best_symbol is None:
        return

    # 如果持有其他标的则先卖
    for sym in list(engine._broker.positions.keys()):
        if sym != best_symbol:
            held = engine._broker.positions[sym]
            bars = engine.get_visible_bars(sym)
            price = bars[-1]["close"]
            engine._broker.sell(sym, held, price)
            print(f"  {date} | 卖出 {sym} x {held} @ {price:.2f}")

    # 买入最强标的
    if best_symbol not in engine._broker.positions:
        bars = engine.get_visible_bars(best_symbol)
        price = bars[-1]["close"]
        volume = int(engine._broker.cash / price / 100) * 100
        if volume > 0:
            engine._broker.buy(best_symbol, volume, price)
            print(f"  {date} | 买入 {best_symbol} x {volume} @ {price:.2f}")
