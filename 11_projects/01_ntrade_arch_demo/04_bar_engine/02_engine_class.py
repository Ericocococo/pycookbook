# coding=utf-8
"""把引擎提取成类 — 分离数据加载、驱动、结果收集。

Python 3.12。
运行: python 02_engine_class.py

演示：
  ① 双标的轮动回测：用 Engine 类驱动双标的策略，打印净值曲线

## 驱动方向的翻转（衔接 01_simplest_loop，别被绕晕）

01_simplest_loop 是 **push**：引擎把数据/资金/持仓当参数"喂"给策略；
本 demo 翻转为 **pull**：策略拿着 engine 引用，自己调
engine.get_visible_bars() 向引擎"要"数据。
真实引擎是 pull 方向（策略体内调模块级函数拉数），06 会组合出最终形态。

## 上一节的问题

所有逻辑都在一个函数里：加载数据、驱动策略、撮合交易、记录净值...
实际项目中这些职责要分开。

## 方案：Engine 类

把引擎拆成三个阶段：
1. __init__: 加载数据、初始化状态
2. run():    逐 bar 驱动
3. result(): 收集结果

ntrade 中 NtBacktestAdapter.run() 的三段式：
    def run(self):
        self._load_data()         # 加载行情
        self._init_engine()       # 创建 C++ 引擎
        return self._run_bars()   # 逐 bar 驱动 + 收集结果

## 学到什么

- 引擎的职责拆分
- 数据 vs 引擎 vs 策略的边界
- Broker（交易撮合）独立出来
"""

from engine_model import BacktestEngine, SimpleBroker
from rotation_strategy import dual_ma_strategy

# ============================================================
# 运行
# ============================================================

def demo01_dual_ma_rotation():
    """① 双标的轮动回测：用 Engine 类驱动双标的策略，打印净值曲线"""
    bars_dict = {
        "000001.SZ": [
            {"date": "2024-01-02", "close": 9.7},
            {"date": "2024-01-03", "close": 9.9},
            {"date": "2024-01-04", "close": 10.0},
            {"date": "2024-01-05", "close": 10.1},
            {"date": "2024-01-08", "close": 10.2},
        ],
        "600519.SH": [
            {"date": "2024-01-02", "close": 1695},
            {"date": "2024-01-03", "close": 1705},
            {"date": "2024-01-04", "close": 1715},
            {"date": "2024-01-05", "close": 1710},
            {"date": "2024-01-08", "close": 1720},
        ],
    }

    broker = SimpleBroker(initial_cash=500_000)
    engine = BacktestEngine(bars_dict, broker, dual_ma_strategy)
    result = engine.run()

    print(f"\n最终资金: {result['final_cash']:,.0f}")
    print(f"最终持仓: {result['final_positions']}")
    print(f"\n净值曲线:")
    for e in result['equity_curve']:
        print(f"  {e['date']}: {e['equity']:>12,.0f}")


if __name__ == "__main__":
    demo01_dual_ma_rotation()
