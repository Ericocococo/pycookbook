"""threading —— Queue 线程安全队列

标准库。Python 3.12。
运行: python 04_queue.py

queue.Queue 是线程安全的 FIFO 队列，内部封装了 Lock + Condition，
是多线程间传递数据的推荐方式，比手动 Lock 更简单安全。

演示：
  ① Queue 基础：put / get / qsize / empty
  ② 生产者-消费者模式（最常见用法）
  ③ 任务完成通知：task_done / join
  ④ 其他队列：LifoQueue（栈）/ PriorityQueue（优先级）
  ⑤ 实际场景：线程池手动实现（Worker + Queue）

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-② queue_basics.py
  ③-⑤ queue_patterns.py
"""
import queue_basics
import queue_patterns


if __name__ == "__main__":
    queue_basics.main()
    queue_patterns.main()
