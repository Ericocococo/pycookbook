"""threading —— 进阶锁：RLock 可重入锁与死锁规避

标准库。Python 3.12。
运行: python rlock_deadlock.py（也可由 02_lock.py 顺序调用）

演示：
  ④ RLock：可重入锁，同一线程可以多次获取
  ⑤ 死锁演示与规避
"""
import threading
import time


def demo04_rlock():
    """④ RLock：可重入锁

    普通 Lock 不可重入：同一线程再次 acquire 同一个 Lock 会死锁。
    RLock 可重入：同一线程可以多次 acquire，每次 acquire 对应一次 release。

    适合：递归函数、方法之间相互调用但都需要锁保护时。
    """
    print("\n④ RLock 可重入锁")

    rlock = threading.RLock()

    def outer():
        with rlock:          # 第一次获取
            print("  outer: 获取锁")
            inner()          # 调用也需要同一把锁的函数
            print("  outer: 释放锁")

    def inner():
        with rlock:          # 同一线程再次获取，RLock 允许，普通 Lock 会死锁
            print("  inner: 再次获取同一把锁（RLock 允许）")

    t = threading.Thread(target=outer)
    t.start()
    t.join()


def demo05_deadlock():
    """⑤ 死锁演示与规避

    死锁：线程 A 持有锁1，等锁2；线程 B 持有锁2，等锁1。
    双方都在等对方释放，永远卡住。

    规避方法：
      1. 固定加锁顺序（所有线程按相同顺序获取多把锁）
      2. 使用 lock.acquire(timeout=N)，超时放弃
      3. 尽量减少持锁范围，不在持锁期间等待另一个锁
    """
    print("\n⑤ 死锁规避（超时版）")

    lock1 = threading.Lock()
    lock2 = threading.Lock()

    def task_a():
        with lock1:
            time.sleep(0.05)
            # 用 timeout 避免无限等待
            got = lock2.acquire(timeout=0.2)
            if got:
                print("  A: 获取 lock1 + lock2，完成")
                lock2.release()
            else:
                print("  A: 等待 lock2 超时，放弃（避免死锁）")

    def task_b():
        with lock2:
            time.sleep(0.05)
            got = lock1.acquire(timeout=0.2)
            if got:
                print("  B: 获取 lock2 + lock1，完成")
                lock1.release()
            else:
                print("  B: 等待 lock1 超时，放弃（避免死锁）")

    t1 = threading.Thread(target=task_a)
    t2 = threading.Thread(target=task_b)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print("  （规避死锁：超时后主动放弃，而非永远等待）")


def main():
    """顺序运行本阶段全部 demo"""
    demo04_rlock()
    demo05_deadlock()


if __name__ == "__main__":
    main()
