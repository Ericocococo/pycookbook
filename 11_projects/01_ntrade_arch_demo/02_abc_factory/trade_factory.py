# coding=utf-8
"""工厂运行时 — 配置 dataclass、Provider 抽象与实现、TradeContext 工厂方法。

被 02_factory_and_lazy_import.py 导入，不单独运行。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List

# ============================================================
# 配置 — ntrade 中的 BacktestConfig / LiveConfig
# ============================================================

@dataclass
class BacktestConfig:
    """回测配置。"""
    symbols: List[str] = field(default_factory=list)
    start: str = "2024-01-01"
    end: str = "2024-12-31"
    initial_cash: float = 1_000_000.0


@dataclass
class LiveConfig:
    """实盘配置。"""
    account_id: str = ""
    broker_url: str = "wss://broker.example.com"


# ============================================================
# 抽象基类（同 01_abc_basics）
# ============================================================

class BaseProvider(ABC):
    @abstractmethod
    def get_data(self, symbol):
        ...

    @abstractmethod
    def place_order(self, symbol, volume):
        ...


# ============================================================
# 具体实现（模拟放在同文件，实际项目中放在不同模块）
# ============================================================

class BacktestProvider(BaseProvider):
    def __init__(self, config: BacktestConfig):
        self._config = config
        print(f"  [BacktestProvider] 加载 {len(config.symbols)} 只标的, "
              f"{config.start} ~ {config.end}")

    def get_data(self, symbol):
        return {"symbol": symbol, "source": "本地CSV", "price": 10.5}

    def place_order(self, symbol, volume):
        return f"[模拟成交] {symbol} x {volume} 股"


class LiveProvider(BaseProvider):
    def __init__(self, config: LiveConfig):
        self._config = config
        print(f"  [LiveProvider] 连接 {config.broker_url}, 账号 {config.account_id}")

    def get_data(self, symbol):
        return {"symbol": symbol, "source": "交易所实时", "price": 10.8}

    def place_order(self, symbol, volume):
        return f"[真实下单] {symbol} x {volume} 股"


# ============================================================
# TradeContext — 带工厂方法的统一入口
# ============================================================

class TradeContext:
    """统一上下文 — ntrade 中的 NtTradeContext。

    策略只通过 TradeContext.backtest(config) 或 TradeContext.live(config) 创建，
    不直接 new BacktestProvider / LiveProvider。
    """

    def __init__(self, mode: str, config, provider: BaseProvider):
        self._mode = mode
        self._config = config
        self._provider = provider

    @classmethod
    def backtest(cls, config: BacktestConfig) -> "TradeContext":
        """工厂方法 — 创建回测上下文。

        ntrade 中的真实代码：
            @classmethod
            def backtest(cls, config):
                from ntrade._impl.backtest._data import NtBacktestDataProvider  # 延迟导入
                from ntrade._impl.backtest._broker import NtBacktestBroker
                ...

        延迟导入的好处：没安装 C++ 引擎时 import ntrade 不报错。
        """
        # 实际项目中这里是延迟导入：
        # from myproject.backtest import BacktestProvider
        provider = BacktestProvider(config)
        return cls(mode="backtest", config=config, provider=provider)

    @classmethod
    def live(cls, config: LiveConfig) -> "TradeContext":
        """工厂方法 — 创建实盘上下文。"""
        provider = LiveProvider(config)
        return cls(mode="live", config=config, provider=provider)

    @property
    def provider(self) -> BaseProvider:
        return self._provider

    @property
    def mode(self) -> str:
        return self._mode
