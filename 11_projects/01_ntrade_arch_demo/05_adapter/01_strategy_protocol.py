# coding=utf-8
"""适配器模式 — 把策略函数包装成引擎能识别的接口。

Python 3.12。
运行: python 01_strategy_protocol.py

演示：
  ① 适配器包装：把普通策略函数包装成引擎要求的 IStrategy 协议对象
  ② 引擎驱动：引擎按生命周期（on_start/next/on_stop）逐 bar 调用策略

【衔接 04】04 的引擎是我们用纯 Python 模拟的，直接调 Python 函数没问题；
真实引擎是 C++（pybind 桥接），它只能调**固定协议**的回调方法——
所以需要一个适配层，把"任意写法的策略函数"翻译成"引擎认得的协议对象"。
真实 ntrade 的 adapter 包装后交给 C++ BacktestEngine 驱动。

## 上一节的问题

策略函数直接接收 engine 引用：strategy(engine)。
但真实引擎（尤其是 C++ 引擎）不认识 Python 函数，
它需要一个固定协议的对象：

    class CPyStrategy:
        def on_start(self): ...
        def next(self): ...
        def on_stop(self): ...

引擎按生命周期调用这些方法，不关心策略具体怎么写。

## 方案：适配器（Adapter / Wrapper）

写一个 StrategyWrapper，把用户的策略函数包装成引擎要求的协议：

    class StrategyWrapper(CPyStrategy):
        def __init__(self, user_fn):
            self._fn = user_fn
        def next(self):
            self._fn()      # 引擎调 next() → 实际执行用户策略

ntrade 中 _BacktestStrategyWrapper 就是这个角色。

## 学到什么

- 适配器模式：接口不兼容时用 Wrapper 转换
- 引擎的生命周期协议（on_start / next / on_stop）
- 策略函数如何被引擎「逐 bar 调用」
"""

from adapter_protocol import Engine, StrategyWrapper

# ============================================================
# 用户写的策略函数 — 只是一个普通函数，不懂什么协议
# ============================================================

def user_strategy():
    """用户的策略函数 — 简单打印。

    用户不想（也不该）去实现 IStrategy，
    他只想写一个函数就完事。
    """
    print("    → 策略执行中: 检查行情, 决定是否下单...")


# ============================================================
# 运行演示
# ============================================================

def demo01_adapter_wrap():
    """① 适配器包装 + 引擎驱动：
    用户只写了一个普通函数，适配器包装成 IStrategy，
    引擎按生命周期（on_start → next × N → on_stop）逐 bar 驱动。
    """
    print("① 适配器包装 + 引擎驱动")
    dates = ["2024-01-02", "2024-01-03", "2024-01-04"]

    # 用户只写了一个函数
    # 适配器把它包装成引擎要求的 IStrategy
    wrapper = StrategyWrapper(user_strategy)

    # 引擎只认识 IStrategy，不知道里面是个普通函数
    engine = Engine(dates, wrapper)
    engine.run()


if __name__ == "__main__":
    demo01_adapter_wrap()
