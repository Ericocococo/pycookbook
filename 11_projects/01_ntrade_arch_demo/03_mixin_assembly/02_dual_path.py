# coding=utf-8
"""C++ 优先 / Python 兜底的双路径模式。

Python 3.12。
运行: python 02_dual_path.py

演示：
  ① C++ 可用：引擎正常时走快速路径
  ② C++ 不可用：引擎异常时自动回退 Python
  ③ 无引擎：引擎为 None 时也能回退

## 实际问题

ntrade 的 Mixin 不是简单返回固定数据，而是：
1. 优先调 C++ 引擎（速度快）
2. C++ 出错或没初始化时，回退到 Python 实现

这个模式在每个 Mixin 中重复出现。

## 学到什么

- try/except 实现「优先路径 + 兜底路径」
- 怎样在 Mixin 中引用共享状态（如 self._engine）
- ntrade 每个 Mixin 的真实模式
"""

from dual_path_provider import BacktestProvider, FastEngine

# 演示函数
# ============================================================

def demo01_cpp_available():
    """① C++ 引擎可用 — 走快速路径。"""
    print("① 场景1：C++ 引擎可用")
    engine = FastEngine(available=True)
    provider = BacktestProvider(engine=engine)
    print(f"  交易日: {provider.get_trading_dates('2024-01-01', '2024-01-05')}")
    print(f"  板块:   {provider.get_sector_list()}")


def demo02_cpp_unavailable():
    """② C++ 引擎不可用 — 自动回退 Python。"""
    print("\n② 场景2：C++ 引擎不可用")
    engine = FastEngine(available=False)
    provider = BacktestProvider(engine=engine)
    print(f"  交易日: {provider.get_trading_dates('2024-01-01', '2024-01-05')}")
    print(f"  板块:   {provider.get_sector_list()}")


def demo03_no_engine():
    """③ 引擎为 None — 也能回退到 Python 兜底。"""
    print("\n③ 场景3：引擎为 None")
    provider = BacktestProvider(engine=None)
    print(f"  交易日: {provider.get_trading_dates('2024-01-01', '2024-01-05')}")
    print(f"  板块:   {provider.get_sector_list()}")


if __name__ == "__main__":
    demo01_cpp_available()
    demo02_cpp_unavailable()
    demo03_no_engine()
