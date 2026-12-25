"""subprocess 进阶 —— Windows 无窗口运行 / asyncio 异步子进程

标准库。Python 3.12。
运行: python advanced_windows_async.py
（由 05_advanced.py 按顺序调用；也可单独运行）

演示：
  ④ Windows 无窗口运行（CREATE_NO_WINDOW）
  ⑤ asyncio 异步子进程：在 async 程序里并发启动多进程
"""
import subprocess
import sys


# ---------------------------------------------------------------------------
# ④ Windows 无窗口运行
# ---------------------------------------------------------------------------

def demo04_windows_no_window():
    """④ Windows 无窗口运行

    Windows 上启动 .exe / .bat 时，默认会弹出黑色控制台窗口（闪一下）。
    在 GUI 程序或服务里调用子进程时，通常不想弹窗。

    术语：
      creationflags           Windows 进程创建标志位（整数，可按位 OR 组合）
      CREATE_NO_WINDOW        不创建控制台窗口（子进程有控制台但不可见）
      DETACHED_PROCESS        完全与父进程控制台分离（用于长期后台进程）

    Python 3.7+ 可以直接用 subprocess.CREATE_NO_WINDOW 常量。
    """
    print("\n④ Windows 无窗口运行")

    if sys.platform != "win32":
        print("  （跳过：仅 Windows 适用）")
        return

    r = subprocess.run(
        ["python", "-c", "print('无窗口运行成功')"],
        capture_output=True,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW,   # Python 3.7+
    )
    print("  结果:", r.stdout.strip())


# ---------------------------------------------------------------------------
# ⑤ asyncio 异步子进程
# ---------------------------------------------------------------------------

def demo05_asyncio():
    """⑤ asyncio 异步子进程

    asyncio 提供 create_subprocess_exec（对应 Popen），
    在 async 函数里用 await 等待子进程，不阻塞事件循环。

    适用场景：
      - Web 服务器（FastAPI/aiohttp）里调用外部命令
      - 同时并发启动多个子进程，等所有子进程都完成

    注意：asyncio.subprocess 不支持 text=True，
    stdout 是 bytes，需要手动 .decode()。
    """
    print("\n⑤ asyncio 异步子进程")

    import asyncio

    async def run_one(cmd, label):
        """运行一条命令并返回输出"""
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        return label, stdout.decode().strip()

    async def main():
        # 并发启动 3 个子进程（asyncio.gather 等所有完成）
        results = await asyncio.gather(
            run_one(["python", "-c", "import time; time.sleep(0.2); print('A')"], "A"),
            run_one(["python", "-c", "import time; time.sleep(0.1); print('B')"], "B"),
            run_one(["python", "-c", "print('C')"], "C"),
        )
        for label, out in results:
            print(f"  进程 {label} 输出: {out}")

    asyncio.run(main())
    print("  （3 个进程并发，总耗时约等于最慢的那个）")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_windows_no_window()
    demo05_asyncio()


if __name__ == "__main__":
    main()
