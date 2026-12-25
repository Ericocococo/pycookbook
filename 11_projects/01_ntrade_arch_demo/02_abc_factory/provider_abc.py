# coding=utf-8
"""Provider ABC 运行时 — 抽象基类 BaseProvider 与回测/实盘/反例实现。

被 01_abc_basics.py 导入，不单独运行。
"""

from abc import ABC, abstractmethod

# ============================================================
# 抽象基类 — 定义「数据提供者必须有哪些方法」
# ============================================================

class BaseProvider(ABC):
    """数据提供者抽象基类。

    ntrade 对应: BaseDataProvider（nt_context.py）
    """

    # ---- 必须实现的方法（@abstractmethod）----
    # 回测/实盘都要用，所以强制子类实现

    @abstractmethod
    def get_data(self, symbol):
        """获取行情数据。子类必须实现。"""
        ...

    @abstractmethod
    def place_order(self, symbol, volume):
        """下单。子类必须实现。"""
        ...

    # ---- 带默认实现的方法 ----
    # 不是所有模式都需要，给个默认行为
    # ntrade 中 subscribe_quote() 默认抛 NotSupportedInBacktestError
    # get_divid_factors() 默认抛 NotImplementedError

    def subscribe_realtime(self, symbol, callback):
        """订阅实时行情 — 仅实盘需要，回测子类不用覆盖。"""
        raise NotImplementedError(f"{self.__class__.__name__} 不支持 subscribe_realtime")


# ============================================================
# 具体实现
# ============================================================

class BacktestProvider(BaseProvider):
    """回测实现 — 必须实现 get_data + place_order，不用管 subscribe_realtime。"""

    def get_data(self, symbol):
        return {"symbol": symbol, "source": "本地CSV", "price": 10.5}

    def place_order(self, symbol, volume):
        return f"[模拟成交] {symbol} x {volume} 股"


class LiveProvider(BaseProvider):
    """实盘实现 — 除了必须方法，还覆盖了 subscribe_realtime。"""

    def get_data(self, symbol):
        return {"symbol": symbol, "source": "交易所实时", "price": 10.8}

    def place_order(self, symbol, volume):
        return f"[真实下单] {symbol} x {volume} 股"

    def subscribe_realtime(self, symbol, callback):
        """实盘覆盖了默认实现，真正支持实时订阅。"""
        print(f"  已订阅 {symbol} 实时行情")
        return 1


# ============================================================
# 演示：少实现一个方法会怎样？
# ============================================================

class BrokenProvider(BaseProvider):
    """故意只实现 get_data，不实现 place_order。"""

    def get_data(self, symbol):
        return {"symbol": symbol, "price": 0}

    # place_order 没实现！
