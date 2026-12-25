# coding=utf-8
"""全局上下文 + 抽象基类 + 工厂方法。

对应 ntrade 中的 ntrade/_impl/_runtime/nt_context.py。

抽象基类 BaseDataProvider / BaseBroker 拆分在 base_contracts.py，
本文件保留线程本地上下文、BacktestConfig 与 TradeContext 工厂。
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Any, Dict, List

from base_contracts import BaseBroker, BaseDataProvider


# ============================================================
# 线程本地上下文（对齐真实 nt_context.py：threading.local 而非全局+Lock）
# ============================================================

_local = threading.local()


def set_current_context(ctx: TradeContext) -> None:
    """设置当前线程的上下文（只影响本线程）。"""
    _local.ctx = ctx


def get_current_context() -> TradeContext:
    """获取当前线程的上下文。未初始化抛 RuntimeError（fail-fast）。"""
    ctx = getattr(_local, "ctx", None)
    if ctx is None:
        raise RuntimeError("TradeContext 未初始化")
    return ctx


def clear_current_context() -> None:
    """清除当前线程的上下文（run() 的 finally 中调用）。"""
    if hasattr(_local, "ctx"):
        del _local.ctx


# ============================================================
# 配置
# ============================================================

@dataclass
class BacktestConfig:
    """回测配置。对应 ntrade 的 BacktestConfig。"""
    symbols: List[str] = field(default_factory=list)
    start: str = "2024-01-01"
    end: str = "2024-12-31"
    initial_cash: float = 1_000_000.0


# ============================================================
# TradeContext — 统一入口
# ============================================================

class TradeContext:
    """策略运行上下文。对应 ntrade 的 NtTradeContext。"""

    def __init__(self, config: BacktestConfig,
                 data_provider: BaseDataProvider, broker: BaseBroker):
        self._config = config
        self._data_provider = data_provider
        self._broker = broker

    @classmethod
    def backtest(cls, config: BacktestConfig) -> TradeContext:
        """工厂方法 — 创建回测上下文（延迟导入）。"""
        from backtest_impl import BacktestDataProvider
        from broker import BacktestBroker
        provider = BacktestDataProvider(config)
        broker = BacktestBroker(config.initial_cash)
        return cls(config=config, data_provider=provider, broker=broker)

    @property
    def data_provider(self) -> BaseDataProvider:
        return self._data_provider

    @property
    def broker(self) -> BaseBroker:
        return self._broker

    @property
    def config(self) -> BacktestConfig:
        return self._config

    def run(self, strategy_fn) -> Dict[str, Any]:
        """运行回测。对应 ntrade 的 NtTradeContext.run()。"""
        set_current_context(self)
        try:
            from engine import BacktestEngine
            engine = BacktestEngine(self, strategy_fn)
            return engine.run()
        finally:
            clear_current_context()
