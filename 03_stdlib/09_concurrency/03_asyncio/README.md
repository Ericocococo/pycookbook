# asyncio —— 协程与异步 IO

标准库 `asyncio` 配方，演示单线程事件循环下的协程并发、异步同步原语与异步 IO。概念与选型见[并发 README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_coroutine.py](01_coroutine.py) | async/await 基础、asyncio.run 入口、await 让出控制权、asyncio.sleep 与协程链式调用 |
| [02_task_gather.py](02_task_gather.py) | gather 并发、create_task 后台任务、与顺序执行的速度对比、return_exceptions、wait，以及 TaskGroup 结构化并发 |
| [03_queue_sync.py](03_queue_sync.py) | asyncio.Queue 生产者-消费者、asyncio.Event、asyncio.Lock 与 asyncio.Semaphore 限流 |
| [04_streams.py](04_streams.py) | asyncio.timeout 与 wait_for 超时控制、to_thread 包装阻塞函数、run_in_executor，以及 open_connection 异步 TCP 客户端 |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
cd 03_stdlib/09_concurrency/03_asyncio
python 01_coroutine.py
python 02_task_gather.py
python 03_queue_sync.py
python 04_streams.py
```

注意：[04_streams.py](04_streams.py) 在脚本内启动临时本地回声服务器，不访问外网。
