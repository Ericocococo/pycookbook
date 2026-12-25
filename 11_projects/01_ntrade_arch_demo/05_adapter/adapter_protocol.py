# coding=utf-8
"""适配器协议 — IStrategy 引擎协议、演示 Engine 与 StrategyWrapper 包装器。

被 01_strategy_protocol.py 导入，不单独运行。
"""

from abc import ABC, abstractmethod

# ============================================================
# 引擎的策略协议（C++ 引擎要求的接口）
# ============================================================

class IStrategy(ABC):
    """策略协议 — 引擎通过这些方法驱动策略。

    ntrade 对应: CPyStrategy（C++ 端定义的接口）
    - on_start():  回测开始时调用一次
    - next():      每个 bar 调用一次（策略决策点）
    - on_stop():   回测结束时调用一次
    """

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
# 引擎 — 只认识 IStrategy 协议
# ============================================================

class Engine:
    """回测引擎 — 按协议驱动策略。

    引擎不知道策略的具体逻辑，只按生命周期调用接口。
    """

    def __init__(self, dates, strategy: IStrategy):
        self._dates = dates
        self._strategy = strategy

    def run(self):
        print("[Engine] 调用 on_start()")
        self._strategy.on_start()

        for i, date in enumerate(self._dates):
            print(f"[Engine] bar {i+1}/{len(self._dates)} ({date}) → 调用 next()")
            self._strategy.next()

        print("[Engine] 调用 on_stop()")
        self._strategy.on_stop()


# ============================================================
# 适配器 — 把普通函数包装成 IStrategy
# ============================================================

class StrategyWrapper(IStrategy):
    """策略适配器 — 把用户函数包装成引擎要求的 IStrategy。

    ntrade 对应: _BacktestStrategyWrapper（_adapter.py 中的内部类）

    ntrade 的真实代码：
        class _BacktestStrategyWrapper:
            def __init__(self, strategy_fn, ctx):
                self._fn = strategy_fn
                self._ctx = ctx

            def init_cppctx(self, cpp_ctx):
                # C++ 引擎注入上下文（注入 broker + data_provider 的 C++ 引用）
                ...

            def on_start(self):
                self._ctx.after_init()

            def next(self):
                self._fn()          # ← 用户策略在这里执行

            def on_stop(self):
                self._ctx.on_stop()
    """

    def __init__(self, user_fn, on_start_fn=None, on_stop_fn=None):
        self._fn = user_fn
        self._on_start = on_start_fn
        self._on_stop = on_stop_fn

    def on_start(self):
        if self._on_start:
            self._on_start()
        print("  [Wrapper] 策略已就绪")

    def next(self):
        self._fn()

    def on_stop(self):
        if self._on_stop:
            self._on_stop()
        print("  [Wrapper] 策略已结束")
