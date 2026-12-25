"""contextlib 工具阶段 1 —— suppress 与 ExitStack

Python 3.12。
运行: python contextlib_sync.py
（由 03_contextlib_tools.py 按顺序调用；也可单独运行）

演示：
  ① suppress：静默指定异常
  ② ExitStack：动态注册多个 CM
  ③ ExitStack 作为资源组 + 回调
"""

import os
import tempfile
from contextlib import suppress, ExitStack


# ---------------------------------------------------------------------------
# ① suppress
# ---------------------------------------------------------------------------

def demo01_suppress():
    """① suppress：静默指定异常，等价于 try/except: pass"""
    print("① suppress")

    # 传统写法
    try:
        os.remove("/tmp/nonexistent_file.txt")
    except FileNotFoundError:
        pass

    # suppress 写法：更简洁，意图更明确
    with suppress(FileNotFoundError):
        os.remove("/tmp/nonexistent_file.txt")
    print("  删除不存在文件后正常继续（FileNotFoundError 被 suppress）")

    # 可以同时 suppress 多个异常类型
    with suppress(FileNotFoundError, PermissionError):
        raise FileNotFoundError("示例")
    print("  多类型 suppress 正常工作")

    # suppress 不是万能的——只在确实无所谓时用
    # 不要用来吞掉所有异常：suppress(Exception) 是坏味道


# ---------------------------------------------------------------------------
# ② ExitStack：动态注册
# ---------------------------------------------------------------------------

def demo02_exitstack_dynamic():
    """② ExitStack：运行时动态决定打开哪些资源"""
    print("\n② ExitStack 动态注册")

    # 创建若干临时文件
    paths = []
    for i in range(3):
        f = tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=f"_{i}.txt")
        f.write(f"文件 {i}")
        f.close()
        paths.append(f.name)

    try:
        # 动态注册——文件数量在运行时确定
        with ExitStack() as stack:
            handles = [stack.enter_context(open(p)) for p in paths]
            print(f"  打开了 {len(handles)} 个文件")
            for i, h in enumerate(handles):
                print(f"  文件{i}: {h.read()!r}")
        # 离开 with 块，所有文件自动关闭
        print(f"  全部关闭: {all(h.closed for h in handles)}")
    finally:
        for p in paths:
            os.unlink(p)


# ---------------------------------------------------------------------------
# ③ ExitStack 作为资源组 + 回调
# ---------------------------------------------------------------------------

def demo03_exitstack_callback():
    """③ ExitStack.callback：注册任意清理函数"""
    print("\n③ ExitStack + callback")

    def cleanup(label: str):
        print(f"  [cleanup] {label}")

    with ExitStack() as stack:
        # 注册普通上下文管理器
        stack.enter_context(suppress(Exception))

        # 注册清理回调（任意函数）
        stack.callback(cleanup, "回调A")
        stack.callback(cleanup, "回调B")

        print("  with 块内正常执行")
        # 离开时按 LIFO 顺序执行：回调B → 回调A

    # ExitStack.pop_all()：把所有注册的 CM 转移出去（延迟清理）
    outer = ExitStack()
    inner = ExitStack()
    inner.callback(cleanup, "转移回调")
    inner.pop_all().close  # 转移到 outer（此处简化演示）
    outer.close()


def main():
    demo01_suppress()
    demo02_exitstack_dynamic()
    demo03_exitstack_callback()


if __name__ == "__main__":
    main()
