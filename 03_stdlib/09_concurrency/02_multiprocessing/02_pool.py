"""multiprocessing —— Pool 进程池

标准库。Python 3.12。
运行: python 02_pool.py

Pool 管理一组工作进程，避免频繁创建/销毁进程的开销。
把任务分发给工作进程，收集结果。

演示：
  ① map：最常用，把函数映射到列表
  ② starmap：多参数版 map
  ③ apply_async：异步提交单个任务，不阻塞
  ④ imap / imap_unordered：惰性版 map，适合大数据
  ⑤ 进程池上下文管理器（with Pool）

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-② pool_map.py（提供 square / slow_square / add 等任务函数）
  ③-⑤ pool_async.py
"""
import pool_map
import pool_async


if __name__ == "__main__":
    pool_map.main()
    pool_async.main()
