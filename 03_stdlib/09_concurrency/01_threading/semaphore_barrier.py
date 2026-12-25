"""threading —— Semaphore / Barrier 并发控制

标准库。Python 3.12。
运行: python semaphore_barrier.py（也可由 03_event_condition.py 顺序调用）

演示：
  ③ Semaphore：限制同时访问资源的线程数量
  ④ Barrier：等所有线程到达同一个点再一起继续
"""
import threading
import time
import random


def demo03_semaphore():
    """③ Semaphore：限制并发数量

    术语：
      Semaphore(n)  内部计数器初始为 n
      acquire()     计数器 -1；为 0 时阻塞等待
      release()     计数器 +1；唤醒一个等待的线程

    典型用途：连接池（限制同时最多 N 个数据库连接）、
             限流（限制同时请求数）。
    """
    print("\n③ Semaphore 限制并发数")

    sem = threading.Semaphore(3)   # 同时最多 3 个线程执行

    def worker(n):
        with sem:
            print(f"  [工人{n}] 开始工作（当前并发受限 ≤3）")
            time.sleep(0.2)
            print(f"  [工人{n}] 完成")

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def demo04_barrier():
    """④ Barrier：同步屏障

    术语：
      Barrier(n)  需要 n 个线程全部到达 wait() 才能继续
      wait()      到达屏障并等待；当 n 个线程都到达时，同时释放

    典型用途：并行计算的阶段分隔（所有线程完成第一阶段才进入第二阶段）。
    """
    print("\n④ Barrier 同步屏障")

    N = 4
    barrier = threading.Barrier(N)

    def worker(n):
        delay = random.uniform(0.1, 0.4)
        print(f"  [线程{n}] 第一阶段，耗时 {delay:.2f}s")
        time.sleep(delay)
        print(f"  [线程{n}] 到达屏障，等待其他线程...")
        barrier.wait()           # 等所有 N 个线程都到达
        print(f"  [线程{n}] 全员到齐，开始第二阶段")

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(N)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def main():
    """顺序运行本阶段全部 demo"""
    demo03_semaphore()
    demo04_barrier()


if __name__ == "__main__":
    main()
