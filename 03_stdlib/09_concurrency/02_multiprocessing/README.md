# multiprocessing —— 多进程与进程间通信

标准库 `multiprocessing` 配方，演示绕过 GIL 的多进程执行、进程池与进程间数据交换。概念与选型见[并发 README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_process.py](01_process.py) | Process 创建与 start/join、进程隔离、传参与返回值、进程 ID，以及 CPU 密集任务下与线程的耗时对比 |
| [02_pool.py](02_pool.py) | Pool 的 map、starmap、apply_async、imap、imap_unordered 与 with Pool 上下文管理 |
| [03_queue_pipe.py](03_queue_pipe.py) | Queue 进程间传值与生产者-消费者、Pipe 单向与双向通信 |
| [04_shared_memory.py](04_shared_memory.py) | Value 共享数值、Array 共享数组、Manager 共享 list/dict、SharedMemory 原始共享内存块，以及共享内存加锁保护 |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
cd 03_stdlib/09_concurrency/02_multiprocessing
python 01_process.py
python 02_pool.py
python 03_queue_pipe.py
python 04_shared_memory.py
```

注意：Windows 下 `multiprocessing` 采用 spawn 启动进程，脚本已内置 `if __name__ == "__main__":` 入口，需作为脚本直接运行。
