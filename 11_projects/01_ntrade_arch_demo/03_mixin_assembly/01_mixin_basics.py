# coding=utf-8
"""Mixin 多继承组装 — 把大类拆成小模块。

Python 3.12。
运行: python 01_mixin_basics.py

演示：
  ① Mixin 组装：创建 BacktestProvider 并调用各维度方法
  ② MRO 查看：打印方法解析顺序
  ③ isinstance 检查：组装后的类仍是 BaseProvider 的子类

【主线提示】策略在 01 定型（无参函数），02 给 provider 立了接口约束，
本阶段把 provider 从"几个方法"做成"完整服务"：按数据维度拆 Mixin 再组装。

## 上一节的问题

BacktestProvider 要实现很多方法（行情、日历、板块、财务、除权除息...），
全写在一个类里会变成几千行的巨型类。

## 方案：Mixin 组装

把每个数据维度拆成独立的 Mixin 类，最终通过多继承组合：

    class BacktestProvider(
        MarketMixin,       # 行情
        CalendarMixin,     # 日历
        SectorMixin,       # 板块
        BaseProvider,      # 抽象基类
    ): pass

ntrade 中 NtBacktestDataProvider 就是这样组装的，6 个 Mixin：
MarketMixin / CalendarMixin / StockInfoMixin / SectorMixin / FinancialMixin / L2Mixin

## 学到什么

- Mixin 模式：每个 Mixin 只负责一个维度
- 多继承的 MRO（方法解析顺序）
- 为什么 BaseProvider 要放在继承列表最后
"""

from provider_mixins import BacktestProvider, BaseProvider

# ============================================================
# 演示函数
# ============================================================

def demo01_mixin_assembly():
    """① Mixin 组装后的 BacktestProvider — 调用各维度方法。"""
    print("① Mixin 组装后的 BacktestProvider")
    provider = BacktestProvider()
    print(f"  行情(MarketMixin):    {provider.get_data('600519.SH')}")
    print(f"  日历(CalendarMixin):  {provider.get_trading_dates('2024-01-01', '2024-01-05')}")
    print(f"  板块(SectorMixin):    {provider.get_sector_list()}")
    print(f"  成份股(SectorMixin):  {provider.get_stock_list_in_sector('沪深300')}")


def demo02_mro():
    """② 查看 MRO（方法解析顺序）。"""
    print("\n② MRO（方法搜索顺序）")
    for i, cls in enumerate(BacktestProvider.__mro__):
        print(f"  {i}. {cls.__name__}")
    # 输出: BacktestProvider → MarketMixin → CalendarMixin → SectorMixin → BaseProvider → ABC → object
    # 搜索 get_data 时：先找 MarketMixin → 找到了，用它的实现


def demo03_isinstance_check():
    """③ isinstance 检查 — 组装后的类仍是 BaseProvider 的子类。"""
    print("\n③ isinstance 检查")
    provider = BacktestProvider()
    print(f"  isinstance(provider, BaseProvider) = {isinstance(provider, BaseProvider)}")


if __name__ == "__main__":
    demo01_mixin_assembly()
    demo02_mro()
    demo03_isinstance_check()
