# coding=utf-8
"""托管上下文运行时 — Provider、threading.local、use_provider、模块级转发与策略。

被 02_context_manager.py 导入，不单独运行。
"""

import threading
from contextlib import contextmanager

# ---- 线程本地上下文（同 01_context_switch：threading.local，每线程独立） ----

_local = threading.local()


def set_provider(provider):
    _local.provider = provider


def get_provider():
    provider = getattr(_local, "provider", None)
    if provider is None:
        raise RuntimeError("未设置 provider")
    return provider


def clear_provider():
    if hasattr(_local, "provider"):
        del _local.provider


@contextmanager
def use_provider(provider):
    """上下文管理器 — 自动 set/clear。

    ntrade 中 NtTradeContext.run() 用的是 try/finally 实现同样效果：
        set_current_context(self)
        try:
            adapter.run()
        finally:
            clear_current_context()

    这里用 @contextmanager 更 Pythonic。
    """
    set_provider(provider)
    try:
        yield provider
    finally:
        clear_provider()


# ---- 两种 Provider（同 01_context_switch） ----

class BacktestProvider:
    def get_data(self, symbol):
        return {"symbol": symbol, "source": "本地CSV", "price": 10.5}

    def place_order(self, symbol, volume):
        return f"[模拟成交] {symbol} x {volume} 股"


class LiveProvider:
    def get_data(self, symbol):
        return {"symbol": symbol, "source": "交易所实时", "price": 10.8}

    def place_order(self, symbol, volume):
        return f"[真实下单] {symbol} x {volume} 股"


# ---- 模块级函数（同 01_context_switch） ----

def get_data(symbol):
    return get_provider().get_data(symbol)


def place_order(symbol, volume):
    return get_provider().place_order(symbol, volume)


# ---- 策略（同 01_context_switch） ----

def my_strategy():
    data = get_data("600519.SH")
    print(f"  行情来源: {data['source']}, 价格: {data['price']}")
    if data["price"] < 11:
        result = place_order("600519.SH", 1000)
        print(f"  {result}")
