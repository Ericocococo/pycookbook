"""asyncio —— 异步 IO：streams / 超时 / 在线程中运行阻塞代码

标准库。Python 3.12。
运行: python 04_streams.py

演示：
  ① asyncio.timeout / wait_for：给协程设超时
  ② asyncio.to_thread：在线程中运行阻塞函数（不阻塞事件循环）
  ③ loop.run_in_executor：老式在线程/进程中运行
  ④ asyncio.open_connection：异步 TCP 客户端（本地回声服务器）

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-③ timeout_threads.py
  ④ async_tcp.py
"""
import async_tcp
import timeout_threads


if __name__ == "__main__":
    timeout_threads.main()
    async_tcp.main()
