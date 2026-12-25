"""asyncio 进阶 —— 线程池、异步迭代、异步上下文、服务常驻

Python 3.12。
运行: python 02_advanced.py

演示：
  ① run_in_executor：阻塞代码丢线程池，不卡事件循环
  ② async for：异步迭代器，每次迭代都 await 下一次数据
  ③ async with：异步上下文管理器，进入/退出都需要等待
  ④ yield / await / async yield：三种暂停机制对比
  ⑤ asyncio.Future：永久挂起，服务端不退出

学习阶段：
  ①–③ run_in_executor / async for / async with → asyncio_advanced.py
  ④ yield / await / async yield 对比 → asyncio_yield_await.py
  ⑤ asyncio.Future 永久挂起 → asyncio_future.py

当前入口仅启用 ⑤（其余阶段默认注释，可按需取消注释或单独运行模块）。
"""
import asyncio_advanced
import asyncio_yield_await
import asyncio_future


if __name__ == "__main__":
    # 其余阶段默认注释，需要时取消注释：
    # asyncio_advanced.main()
    # asyncio_yield_await.main()
    asyncio_future.main()
