"""asyncio —— Task 与 gather 并发执行

标准库。Python 3.12。
运行: python 02_task_gather.py

直接 await 协程是顺序执行。
要并发执行多个协程，用 asyncio.gather 或 asyncio.create_task。

演示：
  ① asyncio.gather：并发等待多个协程
  ② asyncio.create_task：后台运行，不立即等待
  ③ gather vs 顺序：速度对比
  ④ 异常处理：gather 的 return_exceptions
  ⑤ asyncio.wait：更精细的控制（超时 / 任意完成）
  ⑥ TaskGroup（Python 3.11+）：结构化并发

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-③ gather_basics.py
  ④-⑥ gather_advanced.py
"""
import gather_basics
import gather_advanced


if __name__ == "__main__":
    gather_basics.main()
    gather_advanced.main()
