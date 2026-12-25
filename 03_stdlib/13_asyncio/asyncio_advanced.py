"""asyncio 进阶 —— 线程池、异步迭代、异步上下文

Python 3.12。
运行: python asyncio_advanced.py
（由 02_advanced.py 按顺序调用；也可单独运行）

演示：
  ① run_in_executor：阻塞代码丢线程池，不卡事件循环
  ② async for：异步迭代器，每次迭代都 await 下一次数据
  ③ async with：异步上下文管理器，进入/退出都需要等待
"""
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor


# ---------------------------------------------------------------------------
# ① run_in_executor
# ---------------------------------------------------------------------------

def demo01_executor():
    """① run_in_executor：阻塞函数丢线程池，事件循环不被卡住"""
    print("① run_in_executor 丢线程池")

    def blocking_read(n: int) -> str:
        time.sleep(0.3)                   # 同步阻塞，会卡线程
        return f"读到 {n} 字节"

    async def main():
        loop = asyncio.get_event_loop()

        # ── 方式一：None = 用默认线程池 ──
        # 默认线程数 = min(32, os.cpu_count() + 4)，偶尔用完全够
        data = await loop.run_in_executor(None, blocking_read, 100)
        print(f"  默认池: {data}")

        # ── 方式二：传 ThreadPoolExecutor 实例，控制线程数 ──
        pool = ThreadPoolExecutor(max_workers=2)
        data2 = await loop.run_in_executor(pool, blocking_read, 50)
        print(f"  自定义池(2线程): {data2}")

        # 多个阻塞并发
        results = await asyncio.gather(
            loop.run_in_executor(None, blocking_read, 50),
            loop.run_in_executor(None, blocking_read, 100),
        )
        print(f"  并发两个: {results}")
        pool.shutdown()

    asyncio.run(main())


# ---------------------------------------------------------------------------
# ② async for
# ---------------------------------------------------------------------------

def demo02_async_for():
    """② async for：每次迭代都 await 下一次数据，如 WebSocket 消息流"""
    print("\n② async for 异步迭代")

    async def data_stream():
        for i in range(4):
            await asyncio.sleep(0.05)
            yield f"消息{i}"

    async def main():
        async for msg in data_stream():
            print(f"  收到: {msg}")

    asyncio.run(main())


# ---------------------------------------------------------------------------
# ③ async with
# ---------------------------------------------------------------------------

def demo03_async_with():
    """③ async with：进入退出都需要等待，如数据库连接 / WebSocket"""
    print("\n③ async with 异步上下文")

    class AsyncConn:
        async def __aenter__(self):
            print("  连接中...")
            await asyncio.sleep(0.1)
            print("  已连接")
            return self

        async def __aexit__(self, *args):
            print("  关闭连接")
            await asyncio.sleep(0.05)

        async def send(self, msg: str):
            print(f"  发送: {msg}")

    async def main():
        async with AsyncConn() as conn:
            await conn.send("hello")

    asyncio.run(main())


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_executor()
    demo02_async_for()
    demo03_async_with()


if __name__ == "__main__":
    main()
