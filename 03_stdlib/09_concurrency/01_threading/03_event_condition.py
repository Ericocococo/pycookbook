"""threading —— Event / Condition / Semaphore 线程同步

标准库。Python 3.12。
运行: python 03_event_condition.py

演示：
  ① Event：一个线程通知另一个线程"某事发生了"
  ② Condition：更精细的通知，配合 wait / notify
  ③ Semaphore：限制同时访问资源的线程数量
  ④ Barrier：等所有线程到达同一个点再一起继续

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-② event_condition.py
  ③-④ semaphore_barrier.py
"""
import event_condition
import semaphore_barrier


if __name__ == "__main__":
    event_condition.main()
    semaphore_barrier.main()
