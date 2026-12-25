# coding=utf-8
"""撮合口径运行时 — BARS、决策函数与两种成交口径（当日收盘 / 次日开盘挂单队列）。

被 03_matching_timing.py 导入，不单独运行。
"""

# ============================================================
# 行情数据（制造跳空高开，让两种口径差异明显）
# ============================================================

BARS = [
    {"date": "01-02", "open": 10.0, "high": 10.3, "low": 9.9,  "close": 10.1},
    {"date": "01-03", "open": 10.2, "high": 10.6, "low": 10.1, "close": 10.5},  # 收盘新高
    {"date": "01-05", "open": 10.8, "high": 11.2, "low": 10.7, "close": 11.0},  # ★跳空高开
    {"date": "01-06", "open": 11.0, "high": 11.1, "low": 10.4, "close": 10.5},  # 回落
]


def decide(i, position):
    """决策函数：看截至 bar i 的行情，决定买/卖（只看 close）。

    - 空仓且 close 连涨两天 → 想买入
    - 持仓且 close 转跌 → 想卖出
    返回 "buy" / "sell" / None。注意：只做决策，不负责成交——成交归引擎。
    """
    if i < 1:
        return None
    rising = BARS[i]["close"] > BARS[i - 1]["close"]
    if position == 0 and rising and BARS[i]["close"] > 10.0:
        return "buy"
    if position > 0 and not rising:
        return "sell"
    return None


# ============================================================
# 口径 A：当日收盘成交（01_simplest_loop/02_engine_class 的简化，教学对照用）
# ============================================================

def run_same_day_close(initial_cash=100_000):
    """简化口径：信号出现当天按收盘价成交。"""
    cash = initial_cash
    position = 0
    trades = []

    for i, bar in enumerate(BARS):
        action = decide(i, position)
        if action == "buy" and position == 0:
            position = int(cash / bar["close"] / 100) * 100
            cash -= position * bar["close"]
            trades.append(("买入", bar["date"], bar["close"]))
        elif action == "sell" and position > 0:
            cash += position * bar["close"]
            trades.append(("卖出", bar["date"], bar["close"]))
            position = 0

    equity = cash + position * BARS[-1]["close"]
    return trades, equity


# ============================================================
# 口径 B：挂单队列，次 bar 撮合（真实引擎口径）
# ============================================================

def run_pending_queue(initial_cash=100_000):
    """真实口径：决策当天只挂单，下一根 bar 开盘撮合。"""
    cash = initial_cash
    position = 0
    pending = None        # 挂单队列（演示单标的单笔足够）："buy"/"sell"
    trades = []

    for i, bar in enumerate(BARS):
        # ① 撮合上一轮挂单：市价单按"当前 bar"的开盘价成交
        if pending == "buy" and position == 0:
            position = int(cash / bar["open"] / 100) * 100
            cash -= position * bar["open"]
            trades.append(("买入", bar["date"], bar["open"]))  # 开盘价不是昨天收盘价
        elif pending == "sell" and position > 0:
            cash += position * bar["open"]
            trades.append(("卖出", bar["date"], bar["open"]))
            position = 0
        pending = None

        # ② 策略决策（收盘后）→ 只挂单，今天不再成交
        action = decide(i, position)
        if action in ("buy", "sell"):
            pending = action

    # 演示到尾：挂单没有下一根 bar 撮合了 → 作废（真实引擎换日清算同样作废）
    if position > 0:
        equity = cash + position * BARS[-1]["close"]
    else:
        equity = cash
    return trades, equity
