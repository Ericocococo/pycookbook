# coding=utf-8
"""双模式策略兼容 — 一个适配器支持两种写法。

Python 3.12。
运行: python 02_dual_mode.py

演示：
  ① 单函数模式：xtquant 风格，策略是一个无参函数
  ② 生命周期模式：qmttools 风格，init + handlebar 双回调

## 实际问题

ntrade 要兼容两种策略写法：

模式一 — 单函数（xtquant 风格）:
    def strategy():
        data = ntdata.get_market_data_ex(...)
        nttrader.order_stock(...)

模式二 — init/handlebar（qmttools 风格）:
    def init(context):
        context.stock_code = "600519.SH"

    def handlebar(context):
        context.buy("600519.SH", 1000)

两种写法都要能跑。引擎不改，靠适配器搞定。

## 方案

StrategyWrapper 根据传入参数判断模式：
- 只传 strategy_fn → 单函数模式（next 直接调 fn）
- 传 init_fn + handlebar → 生命周期模式（on_start 调 init，next 调 handlebar）

【真实做法对比】ntrade 不是手动传参选模式——策略文件加载后由
strategy_loader 按函数名自动探测（有 handlebar/handle_bar → lifecycle，
否则找 strategy/macd_strategy → single），再用 inspect.signature 内省
handlebar 是否声明第二参。自动探测见 03_auto_detect.py。

## 学到什么

- 同一个适配器支持多种策略接口
- ntrade 如何实现 xtquant/qmttools 双兼容
- （自动探测版见 03_auto_detect.py）
"""

from bar_context import BarContext
from dual_mode_adapter import Engine, StrategyWrapper

# ============================================================
# 两种策略写法
# ============================================================

# 写法一：单函数（xtquant 风格）
def simple_strategy():
    """策略不需要 context，直接用模块级函数。"""
    print("    → [单函数策略] 检查行情, 决策...")


# 写法二：init + handlebar（qmttools 风格）
def init(context: BarContext):
    """初始化：设置参数。"""
    context.symbol = "600519.SH"
    context.cash = 200_000
    print(f"    → [init] 设置标的={context.symbol}, 资金={context.cash}")


def handlebar(context: BarContext):
    """每 bar 调用：策略决策。"""
    print(f"    → [handlebar] bar={context.bar_index}, "
          f"持仓={context.position}, 决策中...")
    if context.bar_index == 2 and context.position == 0:
        context.buy(context.symbol, 100)


# ============================================================
# 运行演示
# ============================================================

def demo01_single_fn():
    """① 单函数模式：xtquant 风格，策略是一个无参函数，next() 直接调用。"""
    print("① 单函数模式（xtquant 风格）")
    dates = ["2024-01-02", "2024-01-03", "2024-01-04"]
    wrapper = StrategyWrapper(strategy_fn=simple_strategy)
    Engine(dates, wrapper).run()


def demo02_lifecycle():
    """② 生命周期模式：qmttools 风格，init + handlebar 双回调。"""
    print("\n② 生命周期模式（init + handlebar，qmttools 风格）")
    dates = ["2024-01-02", "2024-01-03", "2024-01-04"]
    wrapper = StrategyWrapper(strategy_fn=init, handlebar=handlebar)
    Engine(dates, wrapper).run()
    # 同一个引擎，同一个 Engine.run()，两种策略都能跑
    # ntrade 的 NtQuantTrader.run() 也是这样分派的


if __name__ == "__main__":
    demo01_single_fn()
    demo02_lifecycle()
