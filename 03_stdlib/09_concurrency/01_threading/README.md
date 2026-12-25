# threading —— 线程创建与线程同步

标准库 `threading` 配方，演示多线程创建、共享数据保护与线程间协作。概念与选型见[并发 README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_thread.py](01_thread.py) | Thread 创建与 start/join、args/kwargs 传参、daemon 线程、继承 Thread 写法，以及 current_thread、enumerate、active_count 查询 |
| [02_lock.py](02_lock.py) | 竞态条件、Lock 互斥锁与 with 写法、RLock 可重入锁，以及死锁演示与规避 |
| [03_event_condition.py](03_event_condition.py) | Event 线程通知、Condition 的 wait/notify、Semaphore 限制并发数量、Barrier 等待线程集合 |
| [04_queue.py](04_queue.py) | Queue 的 put/get/qsize/empty、生产者-消费者、task_done/join、LifoQueue/PriorityQueue，以及 Worker+Queue 手写线程池 |
| [lock_basics.py](lock_basics.py) | 阶段模块（可单独运行）：`02_lock.py` 的①-③，竞态条件、Lock 与 with Lock |
| [rlock_deadlock.py](rlock_deadlock.py) | 阶段模块（可单独运行）：`02_lock.py` 的④-⑤，RLock 与死锁规避 |
| [event_condition.py](event_condition.py) | 阶段模块（可单独运行）：`03_event_condition.py` 的①-②，Event 与 Condition |
| [semaphore_barrier.py](semaphore_barrier.py) | 阶段模块（可单独运行）：`03_event_condition.py` 的③-④，Semaphore 与 Barrier |
| [queue_basics.py](queue_basics.py) | 阶段模块（可单独运行）：`04_queue.py` 的①-②，Queue 基础与生产者-消费者 |
| [queue_patterns.py](queue_patterns.py) | 阶段模块（可单独运行）：`04_queue.py` 的③-⑤，task_done/join、其他队列类型与手写线程池 |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
cd 03_stdlib/09_concurrency/01_threading
# 入口脚本（按原顺序调用各阶段模块）
python 01_thread.py
python 02_lock.py
python 03_event_condition.py
python 04_queue.py
# 阶段模块（可单独运行）
python lock_basics.py
python rlock_deadlock.py
python event_condition.py
python semaphore_barrier.py
python queue_basics.py
python queue_patterns.py
```

注意：[02_lock.py](02_lock.py) 中的竞态条件与死锁为故意复现的错误现象，属预期演示。

### lock_basics.py

- 作用：竞态条件、Lock 互斥锁、with Lock 自动释放与 SafeCounter 线程安全计数器。
- 运行：`python lock_basics.py`
- 预期输出：① 不加锁结果可能小于 50000；② 加锁固定 50000；③ with Lock 结果 50000、SafeCounter 结果 1000。

### rlock_deadlock.py

- 作用：RLock 同一线程多次获取锁，以及用 `acquire(timeout=...)` 规避死锁。
- 运行：`python rlock_deadlock.py`
- 预期输出：④ outer/inner 依次打印获取锁；⑤ 两个线程等待对方锁超时后各自打印放弃信息，不会卡死。

### event_condition.py

- 作用：Event 就绪信号，以及 Condition 实现的有界队列生产者-消费者。
- 运行：`python event_condition.py`
- 预期输出：服务初始化完成后客户端才开始请求；生产 6 条、两个消费者共消费 6 条，日志交替顺序随线程调度变化。

### semaphore_barrier.py

- 作用：Semaphore 限制同时最多 3 个工人工作，Barrier 等 4 个线程全部到达后再进入第二阶段。
- 运行：`python semaphore_barrier.py`
- 预期输出：工人分三批完成；4 个线程打印到达屏障后同时打印第二阶段（到达先后与耗时随机）。

### queue_basics.py

- 作用：Queue 容量/满队列 `put_nowait` 抛 `Full`，以及用毒丸 `None` 结束的生产者-消费者。
- 运行：`python queue_basics.py`
- 预期输出：队列满为 True、put_nowait 抛 Full、取出 A/B；② 生产 8 个任务，两个消费者收到退出信号（消费顺序不固定）。

### queue_patterns.py

- 作用：`task_done`/`join` 等待任务完成、LifoQueue 与 PriorityQueue、Worker+Queue 简易线程池。
- 运行：`python queue_patterns.py`
- 预期输出：③ 5 个任务处理完毕后打印 `所有任务已处理完毕`；④ 栈出队 `[3, 2, 1]`、优先级按 1/2/3 输出；⑤ 输出 1..8 的平方列表。
