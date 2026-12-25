"""threading —— Event / Condition 线程同步

标准库。Python 3.12。
运行: python event_condition.py（也可由 03_event_condition.py 顺序调用）

演示：
  ① Event：一个线程通知另一个线程"某事发生了"
  ② Condition：更精细的通知，配合 wait / notify
"""
import threading
import time


def demo01_event():
    """① Event：线程间信号

    术语：
      set()    设置事件（内部标志变为 True），唤醒所有在 wait() 的线程
      clear()  清除事件（内部标志变为 False）
      wait()   阻塞直到事件被 set；可传 timeout 超时返回 False
      is_set() 查询当前状态

    典型用途：一个线程等待另一个线程完成初始化后再启动。
    """
    print("① Event 信号")

    ready = threading.Event()

    def server():
        print("  [服务] 正在初始化...")
        time.sleep(0.3)
        print("  [服务] 初始化完成，发出就绪信号")
        ready.set()

    def client():
        print("  [客户端] 等待服务就绪...")
        ready.wait()          # 阻塞直到 ready.set() 被调用
        print("  [客户端] 服务已就绪，开始请求")

    t1 = threading.Thread(target=server)
    t2 = threading.Thread(target=client)
    t2.start()
    t1.start()
    t1.join()
    t2.join()


def demo02_condition():
    """② Condition：精细通知，配合生产者-消费者

    术语：
      wait()    释放内部锁并阻塞，被 notify 唤醒后重新获取锁
      notify()  唤醒一个在 wait 的线程
      notify_all() 唤醒所有在 wait 的线程

    Condition 内部包含一把 Lock，with cond 先获取锁，
    wait() 释放锁并等待，被唤醒后重新获取锁再继续。
    """
    print("\n② Condition 生产者-消费者")

    items = []
    cond = threading.Condition()
    MAX = 3

    def producer():
        for i in range(6):
            with cond:
                while len(items) >= MAX:
                    print(f"  [生产者] 队列满({len(items)}/{MAX})，等待...")
                    cond.wait()
                items.append(i)
                print(f"  [生产者] 生产 {i}，队列: {items}")
                cond.notify_all()
            time.sleep(0.05)

    def consumer(name):
        for _ in range(3):
            with cond:
                while not items:
                    cond.wait()
                item = items.pop(0)
                print(f"  [{name}] 消费 {item}，队列: {items}")
                cond.notify_all()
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
    demo01_event()
    demo02_condition()


if __name__ == "__main__":
    main()
