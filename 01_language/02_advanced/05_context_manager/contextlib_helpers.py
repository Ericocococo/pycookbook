"""contextlib 工具阶段 2 —— nullcontext 与 closing

Python 3.12。
运行: python contextlib_helpers.py
（由 03_contextlib_tools.py 按顺序调用；也可单独运行）

演示：
  ④ nullcontext：条件性 with
  ⑤ closing：包装只有 close() 的对象
"""

from contextlib import nullcontext, closing


# ---------------------------------------------------------------------------
# ④ nullcontext
# ---------------------------------------------------------------------------

def demo04_nullcontext():
    """④ nullcontext：条件性 with 的占位符"""
    print("\n④ nullcontext")

    def process(data: list, lock=None):
        """lock 可选——有锁用锁，没锁用 nullcontext 占位"""
        cm = lock if lock is not None else nullcontext()
        with cm:
            return sum(data)

    import threading

    real_lock = threading.Lock()

    # 有锁
    result1 = process([1, 2, 3, 4], lock=real_lock)
    print(f"  有锁结果: {result1}")

    # 无锁（nullcontext 当占位符，代码结构不变）
    result2 = process([1, 2, 3, 4])
    print(f"  无锁结果: {result2}")

    # Python 3.10+ nullcontext 支持 enter_result 参数
    with nullcontext("占位对象") as obj:
        print(f"  nullcontext as: {obj!r}")


# ---------------------------------------------------------------------------
# ⑤ closing
# ---------------------------------------------------------------------------

class FakeSocket:
    """模拟只有 close() 方法但没有实现 CM 协议的对象"""

    def __init__(self, host: str):
        self.host = host
        print(f"  [Socket] 连接到 {host}")

    def recv(self) -> bytes:
        return b"data"

    def close(self):
        print(f"  [Socket] 断开 {self.host}")


def demo05_closing():
    """⑤ closing：把有 close() 的对象包装成上下文管理器"""
    print("\n⑤ closing")

    with closing(FakeSocket("example.com:80")) as sock:
        data = sock.recv()
        print(f"  收到: {data!r}")
    # 离开时自动调用 sock.close()


def main():
    demo04_nullcontext()
    demo05_closing()


if __name__ == "__main__":
    main()
