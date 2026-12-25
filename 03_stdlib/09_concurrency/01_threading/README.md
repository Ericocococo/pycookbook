# threading —— 线程创建与线程同步

标准库 `threading` 配方，演示多线程创建、共享数据保护与线程间协作。概念与选型见[并发 README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_thread.py](01_thread.py) | Thread 创建与 start/join、args/kwargs 传参、daemon 线程、继承 Thread 写法，以及 current_thread、enumerate、active_count 查询 |
| [02_lock.py](02_lock.py) | 竞态条件、Lock 互斥锁与 with 写法、RLock 可重入锁，以及死锁演示与规避 |
| [03_event_condition.py](03_event_condition.py) | Event 线程通知、Condition 的 wait/notify、Semaphore 限制并发数量、Barrier 等待线程集合 |
| [04_queue.py](04_queue.py) | Queue 的 put/get/qsize/empty、生产者-消费者、task_done/join、LifoQueue/PriorityQueue，以及 Worker+Queue 手写线程池 |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
cd 03_stdlib/09_concurrency/01_threading
python 01_thread.py
python 02_lock.py
python 03_event_condition.py
python 04_queue.py
```

注意：[02_lock.py](02_lock.py) 中的竞态条件与死锁为故意复现的错误现象，属预期演示。
