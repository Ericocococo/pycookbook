"""threading —— Queue 基础与生产者-消费者

标准库。Python 3.12。
运行: python queue_basics.py（也可由 04_queue.py 顺序调用）

queue.Queue 是线程安全的 FIFO 队列，内部封装了 Lock + Condition，
是多线程间传递数据的推荐方式，比手动 Lock 更简单安全。

演示：
  ① Queue 基础：put / get / qsize / empty
  ② 生产者-消费者模式（最常见用法）
"""
import queue
import threading
import time


def demo01_basic():
    """① Queue 基础

    术语：
      put(item)        放入元素；队列满时阻塞（默认无上限）
      put_nowait(item) 队列满时立刻抛 queue.Full
      get()            取出元素；队列空时阻塞
      get_nowait()     队列空时立刻抛 queue.Empty
      qsize()          当前元素数（不精确，仅供参考）
      empty() / full() 队列是否空/满
    """
    print("① Queue 基础")

    q = queue.Queue(maxsize=3)   # 最大容量 3

    q.put("A")
    q.put("B")
    q.put("C")
    print(f"  队列满: {q.full()}, 大小: {q.qsize()}")

    # put_nowait 队列满时抛 Full
    try:
        q.put_nowait("D")
    except queue.Full:
        print("  队列已满，put_nowait 抛 Full")

    print(f"  get: {q.get()}")
    print(f"  get: {q.get()}")
    print(f"  剩余: {q.qsize()}")


def demo02_producer_consumer():
    """② 生产者-消费者模式

    生产者往队列放任务，消费者从队列取任务。
    Queue 负责线程同步，生产者和消费者不需要手动加锁。

    用 None 作为"毒丸（poison pill）"信号通知消费者退出。
    """
    print("\n② 生产者-消费者")

    q = queue.Queue(maxsize=5)
    CONSUMERS = 2

    def producer():
        for i in range(8):
            q.put(i)
            print(f"  [生产] 生产任务 {i}，队列大小: {q.qsize()}")
            time.sleep(0.05)
        # 每个消费者发一个毒丸
        for _ in range(CONSUMERS):
            q.put(None)

    def consumer(name):
        while True:
            item = q.get()
            if item is None:        # 收到毒丸，退出
                print(f"  [{name}] 收到退出信号")
                break
            print(f"  [{name}] 处理任务 {item}")
            time.sleep(0.1)

    threads = [
        threading.Thread(target=producer),
        threading.Thread(target=consumer, args=("消费者A",)),
        threading.Thread(target=consumer, args=("消费者B",)),
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def main():
    """顺序运行本阶段全部 demo"""
    demo01_basic()
    demo02_producer_consumer()


if __name__ == "__main__":
    main()
