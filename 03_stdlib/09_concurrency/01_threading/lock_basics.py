"""threading —— Lock 基础：竞态条件、互斥锁与 with 写法

标准库。Python 3.12。
运行: python lock_basics.py（也可由 02_lock.py 顺序调用）

演示：
  ① 竞态条件：不加锁时的错误结果
  ② Lock：互斥锁，保护共享数据
  ③ with Lock：推荐写法，自动释放
"""
import threading


def demo01_race_condition():
    """① 竞态条件（Race Condition）

    术语：
      竞态条件  多线程同时读写共享变量，结果依赖线程执行顺序，
               每次运行可能得到不同结果。

    counter += 1 在 CPU 层面是三步：读取 → 加1 → 写回
    两个线程可能同时读到同一个旧值，最终只加了一次。
    """
    print("① 竞态条件（不加锁）")

    counter = 0

    def increment():
        nonlocal counter
        for _ in range(10000):
            counter += 1     # 非原子操作，多线程下不安全

    threads = [threading.Thread(target=increment) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"  期望: 50000，实际: {counter}（可能小于期望，说明有丢失）")


def demo02_lock():
    """② Lock：互斥锁

    术语：
      acquire()  获取锁；若锁已被其他线程持有则阻塞等待
      release()  释放锁；必须和 acquire 配对，否则其他线程永远拿不到锁
      互斥        同一时刻只有一个线程能持有锁
    """
    print("\n② Lock 保护共享数据")

    counter = 0
    lock = threading.Lock()

    def increment():
        nonlocal counter
        for _ in range(10000):
            lock.acquire()
            counter += 1     # 临界区：只有一个线程能同时执行这里
            lock.release()

    threads = [threading.Thread(target=increment) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"  期望: 50000，实际: {counter}（加锁后结果正确）")


def demo03_with_lock():
    """③ with Lock：推荐写法

    with lock 等价于 acquire() + try/finally release()。
    即使临界区抛异常，锁也会被正确释放，不会死锁。
    """
    print("\n③ with Lock（推荐写法）")

    counter = 0
    lock = threading.Lock()

    def increment():
        nonlocal counter
        for _ in range(10000):
            with lock:          # 自动 acquire + release，异常安全
                counter += 1

    threads = [threading.Thread(target=increment) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"  结果: {counter}")

    # 实际场景：线程安全的计数器类
    class SafeCounter:
        def __init__(self):
            self._value = 0
            self._lock = threading.Lock()

        def increment(self):
            with self._lock:
                self._value += 1

        @property
        def value(self):
            with self._lock:
                return self._value

    sc = SafeCounter()
    ts = [threading.Thread(target=sc.increment) for _ in range(1000)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  SafeCounter 结果: {sc.value}（期望 1000）")


def main():
    """顺序运行本阶段全部 demo"""
    demo01_race_condition()
    demo02_lock()
    demo03_with_lock()


if __name__ == "__main__":
    main()
