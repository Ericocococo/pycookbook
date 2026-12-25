"""multiprocessing —— Queue / Pipe 进程间通信

标准库。Python 3.12。
运行: python 03_queue_pipe.py

进程有独立内存，必须通过 IPC（进程间通信）传递数据：
  Queue  多生产者多消费者，线程/进程安全
  Pipe   两个端点的双向管道，速度比 Queue 快，但只适合两个进程

演示：
  ① Queue：进程间传递数据
  ② Queue 生产者-消费者
  ③ Pipe：双向管道
  ④ Pipe 双向通信

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-② queue_ipc.py
  ③-④ pipe_ipc.py
"""
import queue_ipc
import pipe_ipc


if __name__ == "__main__":
    queue_ipc.main()
    pipe_ipc.main()
