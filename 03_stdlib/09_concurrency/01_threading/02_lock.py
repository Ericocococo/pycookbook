"""threading —— Lock / RLock / 竞态条件

标准库。Python 3.12。
运行: python 02_lock.py

演示：
  ① 竞态条件：不加锁时的错误结果
  ② Lock：互斥锁，保护共享数据
  ③ with Lock：推荐写法，自动释放
  ④ RLock：可重入锁，同一线程可以多次获取
  ⑤ 死锁演示与规避

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-③ lock_basics.py
  ④-⑤ rlock_deadlock.py
"""
import lock_basics
import rlock_deadlock


if __name__ == "__main__":
    lock_basics.main()
    rlock_deadlock.main()
