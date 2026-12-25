# coding=utf-8
"""引擎模型 — 交易撮合器 SimpleBroker 与逐 bar 驱动引擎 BacktestEngine。

被 02_engine_class.py 导入，不单独运行。
"""

# ============================================================
# Broker — 交易撮合（从引擎中独立出来）
# ============================================================

class SimpleBroker:
    """交易撮合器。ntrade 对应 NtBacktestBroker → C++ CSimulateBroker。

    职责：管理资金、持仓、订单，不关心行情和策略。
    """

    def __init__(self, initial_cash):
        self.cash = initial_cash
        self.positions = {}   # {symbol: volume}
        self.trades = []

    def buy(self, symbol, volume, price):
        cost = volume * price
        if cost > self.cash:
            return -1
        self.cash -= cost
        self.positions[symbol] = self.positions.get(symbol, 0) + volume
        self.trades.append({"symbol": symbol, "side": "买", "volume": volume, "price": price})
        return len(self.trades)

    def sell(self, symbol, volume, price):
        held = self.positions.get(symbol, 0)
        if volume > held:
            volume = held
        self.cash += volume * price
        self.positions[symbol] = held - volume
        if self.positions[symbol] == 0:
            del self.positions[symbol]
        self.trades.append({"symbol": symbol, "side": "卖", "volume": volume, "price": price})
        return len(self.trades)

    def equity(self, prices):
        """计算总资产 = 现金 + 持仓市值。"""
        market_value = sum(prices.get(s, 0) * v for s, v in self.positions.items())
        return self.cash + market_value


# ============================================================
# Engine — 逐 bar 驱动
# ============================================================

class BacktestEngine:
    """回测引擎。ntrade 对应 NtBacktestAdapter + C++ BacktestEngine。

    职责：加载数据、按时间顺序驱动策略、收集结果。
    不关心策略的具体逻辑，不关心交易撮合细节。
    """

    def __init__(self, bars_dict, broker, strategy_fn):
        """
        参数:
            bars_dict: {symbol: [bar, bar, ...]}，每个 bar 是 dict
            broker: 交易撮合器
            strategy_fn: 策略函数，签名 fn(engine_ctx)
        """
        self._bars = bars_dict
        self._broker = broker
        self._strategy_fn = strategy_fn

        # 所有标的的交易日取并集
        all_dates = set()
        for bars in bars_dict.values():
            all_dates.update(b["date"] for b in bars)
        self._dates = sorted(all_dates)

        self._bar_index = 0

    def get_visible_bars(self, symbol):
        """获取当前 bar 及之前的行情（防未来函数）。"""
        all_bars = self._bars.get(symbol, [])
        return [b for b in all_bars if b["date"] <= self._dates[self._bar_index]]

    def get_current_date(self):
        return self._dates[self._bar_index]

    def run(self):
        """逐 bar 驱动策略。"""
        equity_curve = []

        print(f"[Engine] {self._dates[0]} ~ {self._dates[-1]}, "
              f"共 {len(self._dates)} 个 bar\n")

        for i in range(len(self._dates)):
            self._bar_index = i
            date = self._dates[i]

            # 调用策略（策略通过 engine 引用来获取数据和下单）
            self._strategy_fn(self)

            # 收集当前价格，计算净值
            prices = {}
            for sym, bars in self._bars.items():
                visible = [b for b in bars if b["date"] <= date]
                if visible:
                    prices[sym] = visible[-1]["close"]

            equity = self._broker.equity(prices)
            equity_curve.append({"date": date, "equity": equity})

        return {
            "equity_curve": equity_curve,
            "trades": self._broker.trades,
            "final_cash": self._broker.cash,
            "final_positions": dict(self._broker.positions),
        }
