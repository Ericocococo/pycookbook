"""上下文管理协议阶段 1 —— with 等价展开与最简实现

Python 3.12。
运行: python protocol_basics.py
（由 01_protocol.py 按顺序调用；也可单独运行）

演示：
  ① with 语句等价展开（手动调用 __enter__ / __exit__）
  ② 最简上下文管理器：文件包装器
"""


# ---------------------------------------------------------------------------
# ① with 等价展开
# ---------------------------------------------------------------------------

def demo01_equivalent():
    """① with 语句的等价 try/finally 展开"""
    print("① with 等价展开")

    # with open("README.md") as f: ... 等价于：
    # manager = open("README.md")
    # f = manager.__enter__()
    # try:
    #     ...
    # except:
    #     if not manager.__exit__(*sys.exc_info()):
    #         raise
    # else:
    #     manager.__exit__(None, None, None)

    # 用列表演示（list 没有上下文管理器协议，只是说明调用顺序）
    class TracedCM:
        def __enter__(self):
            print("  __enter__ 被调用")
            return "资源对象"

        def __exit__(self, exc_type, exc_val, tb):
            print(f"  __exit__ 被调用: exc_type={exc_type}")
            return False

    with TracedCM() as resource:
        print(f"  with 块内：resource = {resource!r}")
    print("  with 块后正常继续")


# ---------------------------------------------------------------------------
# ② 最简上下文管理器
# ---------------------------------------------------------------------------

class ManagedFile:
    """文件资源管理器：确保文件无论如何都会被关闭"""

    def __init__(self, path: str, mode: str = "r"):
        self._path = path
        self._mode = mode
        self._file = None

    def __enter__(self):
        self._file = open(self._path, self._mode)
        print(f"  [ManagedFile] 打开 {self._path!r}")
        return self._file                # 返回值绑定到 as 变量

    def __exit__(self, exc_type, exc_val, tb):
        if self._file:
            self._file.close()
            print(f"  [ManagedFile] 关闭 {self._path!r}")
        return False                     # 不抑制异常


def demo02_managed_file():
    """② 文件资源管理器"""
    print("\n② 最简上下文管理器")

    import tempfile, os

    # 创建临时文件用于演示
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as tmp:
        tmp.write("hello, context manager!\n")
        tmp_path = tmp.name

    try:
        with ManagedFile(tmp_path) as f:
            content = f.read()
            print(f"  读取内容: {content.strip()!r}")
        # 离开 with 块后，文件已关闭
        print(f"  文件已关闭: {f.closed}")
    finally:
        os.unlink(tmp_path)


def main():
    demo01_equivalent()
    demo02_managed_file()


if __name__ == "__main__":
    main()
