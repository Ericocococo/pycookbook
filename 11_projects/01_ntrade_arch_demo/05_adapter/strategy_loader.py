# coding=utf-8
"""策略加载器 — 按函数名探测模式、内省签名并驱动策略的模拟引擎。

被 03_auto_detect.py 导入，不单独运行。
"""

import inspect

# ============================================================
# 探测函数 — 从"策略模块"（用 dict 模拟）认出模式
# ============================================================

def collect_strategy_functions(module):
    """按函数名自动探测策略模式（对齐真实 strategy_loader）。

    module: 用 dict 模拟策略模块的命名空间（真实是动态加载的 .py 模块）
    返回: {"mode": "lifecycle"/"single", "strategy_fn"/"init"/"handlebar"...}
    """
    # 别名归一：qmttools 叫 handle_bar / on_backtest_finished，
    # ntrade 兼容收集（真实代码 getattr(mod, "handlebar") or getattr(mod, "handle_bar")）
    init_fn = module.get("init") or module.get("initialize")
    handlebar_fn = module.get("handlebar") or module.get("handle_bar")
    on_stop_fn = module.get("on_stop") or module.get("on_backtest_finished")

    if handlebar_fn is not None:
        # lifecycle 模式：有逐 bar 回调 → 按生命周期驱动
        return {"mode": "lifecycle", "init": init_fn, "handlebar": handlebar_fn,
                "after_init": module.get("after_init"), "on_stop": on_stop_fn}

    # single 模式：strategy / macd_strategy / 第一个可调用
    strategy_fn = module.get("strategy") or module.get("macd_strategy")
    if strategy_fn is None:
        for name, obj in module.items():
            if not name.startswith("_") and callable(obj):
                strategy_fn = obj
                break
    if strategy_fn is None:
        raise RuntimeError("策略模块需定义 handlebar 或 strategy/macd_strategy")
    return {"mode": "single", "strategy_fn": strategy_fn}


# ============================================================
# 适配器 — 把探测结果包装成引擎可驱动的形式
# ============================================================

class Engine:
    """引擎：不关心策略是什么形态，只按 desc 驱动。"""

    def __init__(self):
        self.ctx = {"symbol": "600519.SH"}           # 简化策略上下文
        self.bar_dict = {"600519.SH": {"close": 1715.0}}

    def run(self, desc):
        if desc["mode"] == "lifecycle":
            print("  [Engine] lifecycle 模式: init → handlebar × N")
            if desc["init"]:
                desc["init"]()
            for _ in range(2):
                # handlebar 签名不确定（一参或两参）→ 内省后调用
                call_handlebar(desc["handlebar"], self.ctx, self.bar_dict)
            if desc["on_stop"]:
                desc["on_stop"]()
        else:
            print("  [Engine] single 模式: 直接调策略函数")
            desc["strategy_fn"]()


def call_handlebar(handlebar, context, bar_dict):
    """按函数签名决定传不传 bar_dict（真实用 inspect.signature 判断）。

    为什么需要？qmttools 风格 handlebar(context) 只收一参，
    迅投风格 handlebar(context, bar_dict) 要两参——同一引擎两种都支持。
    """
    params = list(inspect.signature(handlebar).parameters.values())
    if len(params) >= 2:
        handlebar(context, bar_dict)     # 声明了第二参 → 传 bar_dict
    else:
        handlebar(context)               # 只声明一参 → 不传
