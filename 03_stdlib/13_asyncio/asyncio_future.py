"""asyncio 服务常驻 —— asyncio.Future 永久挂起

Python 3.12。
运行: python asyncio_future.py
（由 02_advanced.py 按顺序调用；也可单独运行）

演示：
  ⑤ asyncio.Future：永久挂起，服务端不退出
"""
import asyncio


# ---------------------------------------------------------------------------
# ⑤ Future 永久挂起
# ---------------------------------------------------------------------------

def demo05_future():
    """⑤ await asyncio.Future()：永久挂起，服务端不退出"""
    print("\n⑤ Future 永久挂起")

    async def start_server():
        print("  服务器启动中...")
        await asyncio.sleep(0.5)
        print("  服务器就绪，等待请求...")
        # await asyncio.Future()  # 实际用这句，这里演示不挂

    asyncio.run(start_server())

    print("  实际服务端写法:")
    print("    await asyncio.Future()  # 永不 resolve，取代 while True + sleep")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo05_future()


if __name__ == "__main__":
    main()
