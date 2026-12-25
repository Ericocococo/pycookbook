"""asyncio 基础 —— async/await、并发、事件循环

Python 3.12。
运行: python 01_basic.py

背景：Python 的 GIL 让多线程无法并行计算，但 IO 密集任务（网络、文件读写）
大部分时间在等，asyncio 用单线程 + 协程切换来并发处理，不浪费 CPU。

演示：
  ① async def：定义协程，调用返回 coroutine 对象，不立即执行
  ② await：暂停当前协程，等另一个协程跑完再继续
  ③ asyncio.gather：多个协程一起跑，全部完成才返回
  ④ 串行 vs 并发：依次 await = 串行，gather = 并发
  ⑤ asyncio.run：启动事件循环，跑完协程后关闭循环

学习阶段：
  ①–④ async def / await / gather / 串行 vs 并发 → asyncio_basics.py
  ⑤ asyncio.run → asyncio_run.py

当前入口仅启用 ⑤（其余阶段默认注释，可按需取消注释或单独运行模块）。
"""
import asyncio_basics
import asyncio_run


if __name__ == "__main__":
    # 其余阶段默认注释，需要时取消注释：
    # asyncio_basics.main()
    asyncio_run.main()
