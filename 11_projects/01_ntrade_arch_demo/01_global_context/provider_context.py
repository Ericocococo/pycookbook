# coding=utf-8
"""全局上下文运行时与多线程演示任务（Provider、threading.local、模块级转发、策略、并发任务）。

被 01_context_switch.py 导入，不单独运行。
"""

import threading

# ============================================================
# 第一步：定义两种数据提供者（模拟回测 vs 实盘）
# ============================================================

class BacktestProvider:
    """回测数据提供者 — 从本地文件读数据。"""

    def get_data(self, symbol):
        return {"symbol": symbol, "source": "本地CSV", "price": 10.5}

    def place_order(self, symbol, volume):
        return f"[模拟成交] {symbol} x {volume} 股"


class LiveProvider:
    """实盘数据提供者 — 从交易所拉数据。"""

    def get_data(self, symbol):
        return {"symbol": symbol, "source": "交易所实时", "price": 10.8}

    def place_order(self, symbol, volume):
        return f"[真实下单] {symbol} x {volume} 股"


# ============================================================
# 第二步：线程本地上下文管理（ntrade 中的 nt_context.py）
# ============================================================

# threading.local：每个线程有独立的存储空间
# _local.provider = X 只影响"当前线程"，其他线程 get 不到也改不了
_local = threading.local()


def set_provider(provider):
    """设置当前线程的数据提供者。ntrade 对应 set_current_context()。"""
    _local.provider = provider


def get_provider():
    """获取当前线程的数据提供者。ntrade 对应 get_current_context()。"""
    provider = getattr(_local, "provider", None)
    if provider is None:
        raise RuntimeError("未设置 provider，请先调用 set_provider()")
    return provider


def clear_provider():
    """清除当前线程的提供者。ntrade 对应 clear_current_context()。"""
    if hasattr(_local, "provider"):
        del _local.provider


# ============================================================
# 第三步：模块级函数 — 策略的唯一入口（ntrade 中的 _impl/ntdata.py）
#
# 每个函数只做一件事：转发到 get_provider().xxx()
# 策略代码 import 这些函数就行，不关心谁在背后干活
# ============================================================

def get_data(symbol):
    """获取行情数据。"""
    return get_provider().get_data(symbol)


def place_order(symbol, volume):
    """下单。"""
    return get_provider().place_order(symbol, volume)


# ============================================================
# 第四步：策略函数 — 注意，它不 import 任何具体实现
# ============================================================

def my_strategy():
    """一个简单策略：获取数据，如果价格低于 11 就买入。"""
    data = get_data("600519.SH")
    print(f"  行情来源: {data['source']}, 价格: {data['price']}")
    if data["price"] < 11:
        result = place_order("600519.SH", 1000)
        print(f"  {result}")
    else:
        print("  价格太高，不买")


# ============================================================
# 辅助函数（多线程 demo 用）
# ============================================================

def _backtest_job():
    """回测线程任务：set 回测 provider → 跑两轮 → clear。"""
    set_provider(BacktestProvider())
    try:
        for _ in range(2):
            _run_and_print("回测线程")
    finally:
        clear_provider()


def _live_job():
    """实盘线程任务：set 实盘 provider → 跑两轮 → clear。"""
    set_provider(LiveProvider())
    try:
        for _ in range(2):
            _run_and_print("实盘线程")
    finally:
        clear_provider()


def _run_and_print(name):
    """取一次数据并打印来源（判断该线程拿到的是哪个 provider）。"""
    data = get_data("600519.SH")
    print(f"    [{name}] 行情来源: {data['source']}, 价格: {data['price']}")
