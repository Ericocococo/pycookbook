# coding=utf-8
"""最简逐 bar 引擎运行时 — 模拟行情 BARS、均线策略与 run_backtest。

被 01_simplest_loop.py 导入，不单独运行。
"""

# ============================================================
# 模拟行情数据
# ============================================================

BARS = [
    {"date": "2024-01-02", "close": 9.7,  "volume": 500000},
    {"date": "2024-01-03", "close": 9.9,  "volume": 600000},
    {"date": "2024-01-04", "close": 10.0, "volume": 550000},
    {"date": "2024-01-05", "close": 10.1, "volume": 580000},
    {"date": "2024-01-08", "close": 10.2, "volume": 520000},
]


# ============================================================
# 策略函数 — 接收「截至当前」的行情
# ============================================================

def my_strategy(visible_bars, cash, position):
    """均线策略：3日均价以上买入，以下卖出。

    参数:
        visible_bars: 当前 bar 及之前的行情（已防未来函数）
        cash: 当前资金
        position: 当前持仓数量

    返回:
        action: "buy" / "sell" / None
    """
    if len(visible_bars) < 3:
        return None

    avg_3 = sum(b["close"] for b in visible_bars[-3:]) / 3
    latest = visible_bars[-1]["close"]

    if latest > avg_3 and position == 0:
        return "buy"
    elif latest < avg_3 and position > 0:
        return "sell"
    return None


# ============================================================
# 最简引擎 — 一个 for 循环
# ============================================================

def run_backtest(bars, strategy_fn, initial_cash=100_000):
    """逐 bar 驱动策略。

    这就是回测引擎的全部核心逻辑。
    ntrade 的 C++ 引擎做的事情完全一样，只是多了：
    - 多标的并行
    - 手续费/滑点计算
    - 订单撮合细节
    """
    cash = initial_cash
    position = 0
    buy_price = 0
    equity_curve = []

    print(f"回测开始, 初始资金 {cash:,.0f}\n")

    for i, bar in enumerate(bars):
        # ★ 关键：只给策略看 bars[:i+1]，不让它看到未来
        visible_bars = bars[:i + 1]

        action = strategy_fn(visible_bars, cash, position)

        if action == "buy" and position == 0:
            volume = int(cash / bar["close"] / 100) * 100  # 整百股
            cost = volume * bar["close"]
            cash -= cost
            position = volume
            buy_price = bar["close"]
            print(f"  {bar['date']} | 买入 {volume} 股 @ {bar['close']:.2f}")

        elif action == "sell" and position > 0:
            revenue = position * bar["close"]
            profit = (bar["close"] - buy_price) * position
            cash += revenue
            print(f"  {bar['date']} | 卖出 {position} 股 @ {bar['close']:.2f}, "
                  f"盈亏 {profit:+.0f}")
            position = 0

        else:
            print(f"  {bar['date']} | 持有 (持仓 {position} 股)")

        equity = cash + position * bar["close"]
        equity_curve.append({"date": bar["date"], "equity": equity})

    print(f"\n回测结束, 最终净值 {equity_curve[-1]['equity']:,.0f}")
    return equity_curve
