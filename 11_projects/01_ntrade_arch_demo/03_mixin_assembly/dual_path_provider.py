# coding=utf-8
"""双路径 Provider 运行时 — FastEngine、BaseProvider、双路径 Mixin 与组装类。

被 02_dual_path.py 导入，不单独运行。
"""

from abc import ABC, abstractmethod

# ============================================================
# 模拟外部引擎（对应 ntrade 中的 C++ CDataProvider）
# ============================================================

class FastEngine:
    """模拟 C++ 引擎 — 速度快但可能不可用。"""

    def __init__(self, available=True):
        self._available = available

    def get_trading_dates(self, start, end):
        if not self._available:
            raise RuntimeError("C++ 引擎未初始化")
        return ["2024-01-02", "2024-01-03"]

    def get_sector_list(self):
        if not self._available:
            raise RuntimeError("C++ 引擎未初始化")
        return ["沪深300", "中证500"]


# ============================================================
# Mixin — 双路径模式
# ============================================================

class BaseProvider(ABC):
    @abstractmethod
    def get_trading_dates(self, start, end):
        ...

    @abstractmethod
    def get_sector_list(self):
        ...


class CalendarMixin:
    """日历 Mixin — C++ 优先，Python 兜底。

    ntrade 中 CalendarMixin.get_trading_dates 的真实逻辑：
        try:
            return self._cpp_data_provider.get_trading_dates(start_ns, end_ns)
        except Exception:
            return self._python_fallback_trading_dates(start, end)
    """

    def get_trading_dates(self, start, end):
        # 路径1：尝试走快速引擎
        try:
            result = self._engine.get_trading_dates(start, end)
            print(f"    [CalendarMixin] 走 C++ 快速路径")
            return result
        except Exception:
            pass

        # 路径2：Python 兜底（读本地文件等）
        print(f"    [CalendarMixin] C++ 不可用，走 Python 兜底")
        return ["2024-01-02", "2024-01-03", "2024-01-04"]


class SectorMixin:
    """板块 Mixin — 同样的双路径模式。"""

    def get_sector_list(self):
        try:
            result = self._engine.get_sector_list()
            print(f"    [SectorMixin] 走 C++ 快速路径")
            return result
        except Exception:
            pass

        print(f"    [SectorMixin] C++ 不可用，走 Python 兜底")
        return ["沪深300(py)", "中证500(py)", "科创50(py)"]


# ============================================================
# 组装
# ============================================================

class BacktestProvider(CalendarMixin, SectorMixin, BaseProvider):
    """回测数据提供者 — Mixin 引用 self._engine。

    ntrade 中 _engine 对应 self._cpp_data_provider，
    由 NtBacktestAdapter 在引擎启动时注入。
    """

    def __init__(self, engine=None):
        self._engine = engine
