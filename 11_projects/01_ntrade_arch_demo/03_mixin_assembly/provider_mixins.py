# coding=utf-8
"""Mixin 组装运行时 — BaseProvider、三个维度的 Mixin 与组装后的 BacktestProvider。

被 01_mixin_basics.py 导入，不单独运行。
"""

from abc import ABC, abstractmethod

# ============================================================
# 抽象基类 — 声明所有需要的方法
# ============================================================

class BaseProvider(ABC):
    """数据提供者抽象基类 — 声明全部接口。"""

    @abstractmethod
    def get_data(self, symbol):
        """获取行情数据。"""
        ...

    @abstractmethod
    def get_trading_dates(self, start, end):
        """获取交易日列表。"""
        ...

    @abstractmethod
    def get_sector_list(self):
        """获取板块列表。"""
        ...

    @abstractmethod
    def get_stock_list_in_sector(self, sector):
        """获取板块成份股。"""
        ...


# ============================================================
# Mixin — 每个负责一个数据维度
# ============================================================

class MarketMixin:
    """行情 Mixin — 负责 get_data。

    ntrade 对应: MarketMixin（_data/_market.py）
    """

    def get_data(self, symbol):
        return {"symbol": symbol, "source": "本地CSV", "price": 10.5}


class CalendarMixin:
    """日历 Mixin — 负责 get_trading_dates。

    ntrade 对应: CalendarMixin（_data/_calendar.py）
    """

    def get_trading_dates(self, start, end):
        return ["2024-01-02", "2024-01-03", "2024-01-04"]


class SectorMixin:
    """板块 Mixin — 负责 get_sector_list / get_stock_list_in_sector。

    ntrade 对应: SectorMixin（_data/_sector.py）
    """

    def get_sector_list(self):
        return ["沪深300", "中证500", "科创50"]

    def get_stock_list_in_sector(self, sector):
        if sector == "沪深300":
            return ["600519.SH", "000001.SZ", "601318.SH"]
        return []


# ============================================================
# 组装 — 多继承把 Mixin 拼成完整类
# ============================================================

class BacktestProvider(
    MarketMixin,       # 行情
    CalendarMixin,     # 日历
    SectorMixin,       # 板块
    BaseProvider,      # 抽象基类放最后（MRO 约定）
):
    """回测数据提供者 — Mixin 组装。

    ntrade 中的 NtBacktestDataProvider：
        class NtBacktestDataProvider(
            MarketMixin,
            CalendarMixin,
            StockInfoMixin,
            SectorMixin,
            FinancialMixin,
            L2Mixin,
            BaseDataProvider,
        ): pass

    为什么 BaseProvider 放最后？
    → Python MRO（C3 线性化）从左到右搜索方法。
    → Mixin 的具体实现会覆盖 BaseProvider 的 @abstractmethod。
    → 如果 BaseProvider 放前面，抽象方法会先被找到。
    """
    pass  # 不用写任何代码，全靠 Mixin 提供实现！
