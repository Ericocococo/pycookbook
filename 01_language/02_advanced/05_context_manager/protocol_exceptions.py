"""上下文管理协议阶段 2 —— __exit__ 异常参数与异常抑制

Python 3.12。
运行: python protocol_exceptions.py
（由 01_protocol.py 按顺序调用；也可单独运行）

演示：
  ③ __exit__ 的三个参数：处理异常
  ④ 抑制指定异常（return True）
"""


# ---------------------------------------------------------------------------
# ③ __exit__ 三个参数
# ---------------------------------------------------------------------------

class ExceptionInspector:
    """展示 __exit__ 接收到的异常信息"""

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, tb):
        if exc_type is None:
            print("  __exit__: 正常退出，无异常")
        else:
            print(f"  __exit__: 捕获到异常")
            print(f"    exc_type = {exc_type.__name__}")
            print(f"    exc_val  = {exc_val!r}")
            print(f"    tb       = {type(tb).__name__} 对象")
        return False                     # 不抑制，异常继续传播


def demo03_exit_params():
    """③ __exit__ 的三个参数"""
    print("\n③ __exit__ 参数")

    # 正常退出
    with ExceptionInspector():
        pass

    # 异常退出
    try:
        with ExceptionInspector():
            raise ValueError("测试异常")
    except ValueError:
        print("  ValueError 继续传播并在外部被捕获")


# ---------------------------------------------------------------------------
# ④ 抑制异常
# ---------------------------------------------------------------------------

class SuppressErrors:
    """抑制指定类型的异常（contextlib.suppress 的原理）"""

    def __init__(self, *exc_types):
        self._exc_types = exc_types

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, tb):
        if exc_type is None:
            return False
        suppressed = issubclass(exc_type, self._exc_types)
        if suppressed:
            print(f"  [suppress] 抑制了 {exc_type.__name__}: {exc_val}")
        return suppressed                # True = 抑制，False = 传播


def demo04_suppress():
    """④ 抑制指定异常（return True 的效果）"""
    print("\n④ 抑制异常")

    with SuppressErrors(FileNotFoundError, KeyError):
        raise FileNotFoundError("文件不存在")

    print("  FileNotFoundError 被抑制，程序继续")

    with SuppressErrors(FileNotFoundError):
        raise ValueError("值错误")      # ValueError 不在列表里，会传播

    print("  ← 这行不会打印")           # 不会执行到这里（上面 ValueError 已传播）


def main():
    demo03_exit_params()
    try:
        demo04_suppress()
    except ValueError as e:
        print(f"  外部捕获 ValueError: {e}")


if __name__ == "__main__":
    main()
