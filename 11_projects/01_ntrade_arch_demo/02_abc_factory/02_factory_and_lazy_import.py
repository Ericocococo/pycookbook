# coding=utf-8
"""工厂方法 + 延迟导入 — 按配置自动创建正确的实现。

Python 3.12。
运行: python 02_factory_and_lazy_import.py

演示：
  ① 回测模式：传 BacktestConfig，工厂自动创建 BacktestProvider
  ② 实盘模式：传 LiveConfig，工厂自动创建 LiveProvider

## 上一节的问题

策略启动时要自己创建 BacktestProvider 或 LiveProvider，
还要知道这些类在哪、怎么 import。

## 方案：工厂方法 + 延迟导入

1. 用 dataclass 定义配置（BacktestConfig / LiveConfig）
2. TradeContext 提供 classmethod 工厂：backtest(config) / live(config)
3. 工厂方法内部 import 具体实现 — 未安装的模块不会在 import 时报错

ntrade 中 NtTradeContext.backtest() / .live() 就是这个模式。
实盘依赖 QMT SDK，没安装时 import ntrade 不会报错，
只有真正调 NtTradeContext.live() 时才会触发 import。

## 学到什么

- 工厂方法：策略不 new 对象，让工厂按配置决定
- 延迟导入：解决可选依赖问题
- dataclass 配置对象

## ⚠️ 关于实盘：目前是"接口形状预留"，不是真能跑

本 demo 的 LiveProvider 返回模拟数据是为了演示工厂分发；
真实 ntrade 中 NtTradeContext.live() 能创建成功、run() 也能走到
LiveEngine.start()，但 LiveEngine 是桩——一跑就抛
NotImplementedError（模块注释原文："实盘事件驱动引擎（桩）"）。
"同一份策略回测/实盘随意切换"目前只对回测成立，实盘等 QMT SDK 接入。
"""

from trade_factory import BacktestConfig, LiveConfig, TradeContext

# ============================================================
# 演示函数
# ============================================================

def demo01_backtest_mode():
    """① 回测模式：传 BacktestConfig，工厂自动创建 BacktestProvider。"""
    print("① 回测模式")
    ctx = TradeContext.backtest(BacktestConfig(
        symbols=["600519.SH", "000001.SZ"],
        start="2024-01-01",
        end="2024-06-30",
    ))
    print(f"  模式: {ctx.mode}")
    print(f"  数据: {ctx.provider.get_data('600519.SH')}")


def demo02_live_mode():
    """② 实盘模式：传 LiveConfig，工厂自动创建 LiveProvider。"""
    print("\n② 实盘模式")
    ctx = TradeContext.live(LiveConfig(
        account_id="test_001",
        broker_url="wss://broker.example.com",
    ))
    print(f"  模式: {ctx.mode}")
    print(f"  数据: {ctx.provider.get_data('600519.SH')}")


if __name__ == "__main__":
    demo01_backtest_mode()
    demo02_live_mode()
