"""asyncio —— 协程与事件循环基础

标准库。Python 3.12。
运行: python 01_coroutine.py

协程（coroutine）是可以暂停和恢复的函数。
asyncio 用单线程事件循环调度协程，在 IO 等待时切换到其他协程，
实现高并发而不需要多线程/进程的开销。

演示：
  ① async / await 基础
  ② asyncio.run：运行协程入口
  ③ await 的含义：让出控制权
  ④ asyncio.sleep：异步等待（不阻塞事件循环）
  ⑤ 协程链式调用

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-③ coroutine_basics.py
  ④-⑤ coroutine_pipeline.py
"""
import coroutine_basics
import coroutine_pipeline


if __name__ == "__main__":
    coroutine_basics.main()
    coroutine_pipeline.main()
