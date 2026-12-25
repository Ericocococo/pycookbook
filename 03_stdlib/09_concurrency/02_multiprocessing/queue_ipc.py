"""multiprocessing —— Queue 进程间通信：基础与生产者-消费者

标准库。Python 3.12。
运行: python queue_ipc.py（也可由 03_queue_pipe.py 顺序调用）

进程有独立内存，必须通过 IPC（进程间通信）传递数据：
  Queue  多生产者多消费者，线程/进程安全

Windows 注意：子进程的 target 函数必须定义在模块级别（才能被 pickle）。

演示：
  ① Queue：进程间传递数据
  ② Queue 生产者-消费者
"""
import multiprocessing
import time


def _queue_producer(q):
    """demo01 的子进程目标：循环放入数据，最后放入结束信号"""
    for i in range(5):
        q.put(i)
        print(f"  [生产] 放入 {i}")
        time.sleep(0.05)
    q.put(None)   # 结束信号


def _queue_consumer(q):
    """demo01 的子进程目标：循环取出数据，遇到 None 结束"""
    while True:
        item = q.get()
        if item is None:
            break
        print(f"  [消费] 取出 {item}")


def demo01_queue_basic():
    """① multiprocessing.Queue 基础

    multiprocessing.Queue 和 queue.Queue 接口相同，但支持跨进程通信。
    内部通过管道 + 锁实现，进程安全。
    """
    print("① Queue 基础")

    q = multiprocessing.Queue()

    p1 = multiprocessing.Process(target=_queue_producer, args=(q,))
    p2 = multiprocessing.Process(target=_queue_consumer, args=(q,))
    p1.start()
    p2.start()
    p1.join()
    p2.join()


def _worker_with_result(task_q, result_q):
    """从任务队列取任务，结果放入结果队列"""
    while True:
        task = task_q.get()
        if task is None:
            break
        result = task ** 2
        result_q.put(result)


def demo02_queue_producer_consumer():
    """② Queue 多进程生产者-消费者"""
    print("\n② Queue 多进程生产者-消费者")

    task_q = multiprocessing.Queue()
    result_q = multiprocessing.Queue()
    N_WORKERS = 3

    workers = [multiprocessing.Process(target=_worker_with_result,
                                        args=(task_q, result_q))
               for _ in range(N_WORKERS)]
    for w in workers:
        w.start()

    # 提交任务
    for i in range(9):
        task_q.put(i)
    # 发送结束信号
    for _ in range(N_WORKERS):
        task_q.put(None)

    for w in workers:
        w.join()

    results = []
    while not result_q.empty():
        results.append(result_q.get())
    print("  结果:", sorted(results))


def main():
    """顺序运行本阶段全部 demo"""
    demo01_queue_basic()
    demo02_queue_producer_consumer()


if __name__ == "__main__":
    main()
