# coding=utf-8
"""双模式适配器 — IStrategy、StrategyWrapper 与 Engine。

被 02_dual_mode.py 导入，不单独运行。
"""

from abc import ABC, abstractmethod

from bar_context import BarContext

# ============================================================
# 策略协议（同 01_strategy_protocol）
# ============================================================

class IStrategy(ABC):
    @abstractmethod
    def on_start(self):
        ...

    @abstractmethod
    def next(self):
        ...

    @abstractmethod
    def on_stop(self):
        ...


# ============================================================
# 适配器 — 自动识别模式
# ============================================================

class StrategyWrapper(IStrategy):
    """双模式策略适配器。

    ntrade 中的实现分布在两处：
    - NtQuantTrader.run_backtest(): 判断模式，构造 _wrapped_strategy
    - _BacktestStrategyWrapper: 实际包装

    单函数模式:
        def next(self):
            self._fn()

    生命周期模式:
        def on_start(self):
            self._init_fn(self._ctx)      # 用户的 init(context)
        def next(self):
            self._handlebar(self._ctx)     # 用户的 handlebar(context)
    """

    def __init__(self, strategy_fn=None, init_fn=None, handlebar=None):
        if handlebar is not None:
            # 生命周期模式
            self._mode = "lifecycle"
            self._init_fn = strategy_fn or init_fn  # 第一个参数当 init
            self._handlebar = handlebar
            self._ctx = BarContext()
        elif strategy_fn is not None:
            # 单函数模式
            self._mode = "single"
            self._fn = strategy_fn
        else:
            raise ValueError("至少传入 strategy_fn 或 handlebar")

    def on_start(self):
        if self._mode == "lifecycle" and self._init_fn:
            print("  [Wrapper] 生命周期模式 → 调用 init(context)")
            self._init_fn(self._ctx)
        else:
            print("  [Wrapper] 单函数模式 → 无 init")

    def next(self):
        if self._mode == "lifecycle":
            self._ctx.bar_index += 1
            self._handlebar(self._ctx)
        else:
            self._fn()

    def on_stop(self):
        print(f"  [Wrapper] 策略结束 (模式={self._mode})")


# ============================================================
# 引擎（同 01_strategy_protocol）
# ============================================================

class Engine:
    def __init__(self, dates, strategy: IStrategy):
        self._dates = dates
        self._strategy = strategy

    def run(self):
        self._strategy.on_start()
        for i, date in enumerate(self._dates):
            print(f"\n  --- {date} ---")
            self._strategy.next()
        print()
        self._strategy.on_stop()
