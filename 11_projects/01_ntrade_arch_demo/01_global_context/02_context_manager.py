# coding=utf-8
"""用上下文管理器让 set/clear 更安全

Python 3.12。
运行: python 02_context_manager.py

演示：
  ① 回测模式：with 语句自动 set/clear，异常也能正确清理
  ② 实盘模式：同一策略零改动切换运行模式
  ③ 验证清除：退出 with 后调用会抛 RuntimeError

## 上一节的问题

手动 set_provider / clear_provider 容易忘记 clear，
尤其是策略抛异常时 clear 可能被跳过。

## 方案：上下文管理器

用 with 语句自动管理生命周期：
    with use_provider(BacktestProvider()):
        my_strategy()    # 退出 with 自动 clear

ntrade 中 NtTradeContext.run() 的 try/finally 就是这个思路：
    set_current_context(self)
    try:
        adapter.run()
    finally:
        clear_current_context()

## 学到什么

- 上下文管理器保证资源清理（异常路径也清）
- ntrade 中 set_current_context / clear_current_context 的最佳实践
- 线程本地存储仍是 threading.local（同 01_context_switch，多线程各持各的）
"""

from managed_context import BacktestProvider, LiveProvider, get_data, my_strategy, use_provider

# ============================================================
# 运行演示
# ============================================================


def demo01_backtest():
    """① with 语句回测：即使策略抛异常也能自动 clear。"""
    print("① 回测模式（with 语句）")
    with use_provider(BacktestProvider()):
        my_strategy()


def demo02_live():
    """② with 语句实盘：同一策略零改动切换运行模式。"""
    print("\n② 实盘模式（with 语句）")
    with use_provider(LiveProvider()):
        my_strategy()


def demo03_verify_cleared():
    """③ 验证：退出 with 后上下文已清除，调用会抛 RuntimeError。"""
    print("\n③ 验证上下文已清除")
    try:
        get_data("600519.SH")
    except RuntimeError as e:
        print(f"  正确抛出异常: {e}")


if __name__ == "__main__":
    demo01_backtest()
    demo02_live()
    demo03_verify_cleared()
