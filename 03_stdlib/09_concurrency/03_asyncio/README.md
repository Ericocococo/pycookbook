# asyncio —— 协程与异步 IO

标准库 `asyncio` 配方，演示单线程事件循环下的协程并发、异步同步原语与异步 IO。概念与选型见[并发 README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_coroutine.py](01_coroutine.py) | async/await 基础、asyncio.run 入口、await 让出控制权、asyncio.sleep 与协程链式调用 |
| [02_task_gather.py](02_task_gather.py) | gather 并发、create_task 后台任务、与顺序执行的速度对比、return_exceptions、wait，以及 TaskGroup 结构化并发 |
| [03_queue_sync.py](03_queue_sync.py) | asyncio.Queue 生产者-消费者、asyncio.Event、asyncio.Lock 与 asyncio.Semaphore 限流 |
| [04_streams.py](04_streams.py) | asyncio.timeout 与 wait_for 超时控制、to_thread 包装阻塞函数、run_in_executor，以及 open_connection 异步 TCP 客户端 |
| [coroutine_basics.py](coroutine_basics.py) | 阶段模块（可单独运行）：`01_coroutine.py` 的①-③，async/await 语法、asyncio.run 与 await 让出控制权 |
| [coroutine_pipeline.py](coroutine_pipeline.py) | 阶段模块（可单独运行）：`01_coroutine.py` 的④-⑤，顺序执行耗时与协程链式调用 |
| [gather_basics.py](gather_basics.py) | 阶段模块（可单独运行）：`02_task_gather.py` 的①-③，gather、create_task 与并发/顺序速度对比；提供 `fetch` |
| [gather_advanced.py](gather_advanced.py) | 阶段模块（可单独运行）：`02_task_gather.py` 的④-⑥，return_exceptions、wait 与 TaskGroup |
| [timeout_threads.py](timeout_threads.py) | 阶段模块（可单独运行）：`04_streams.py` 的①-③，timeout/wait_for、to_thread 与 run_in_executor |
| [async_tcp.py](async_tcp.py) | 阶段模块（可单独运行）：`04_streams.py` 的④，本地回声服务器与异步 TCP 客户端 |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
cd 03_stdlib/09_concurrency/03_asyncio
# 入口脚本（按原顺序调用各阶段模块）
python 01_coroutine.py
python 02_task_gather.py
python 03_queue_sync.py
python 04_streams.py
# 阶段模块（可单独运行）
python coroutine_basics.py
python coroutine_pipeline.py
python gather_basics.py
python gather_advanced.py
python timeout_threads.py
python async_tcp.py
```

注意：[04_streams.py](04_streams.py) 在脚本内启动临时本地回声服务器，不访问外网。

### coroutine_basics.py

- 作用：async/await 语法、asyncio.run 入口与 await/阻塞对比。
- 运行：`python coroutine_basics.py`
- 预期输出：① 协程对象未执行，运行后返回 `'done'`；② 计算结果 2；③ 阻塞与异步 sleep 各耗时约 0.1s。

### coroutine_pipeline.py

- 作用：顺序 await 的耗时演示，以及 fetch/process 协程链式调用。
- 运行：`python coroutine_pipeline.py`
- 预期输出：④ 顺序执行总耗时约 0.4s；⑤ 最终结果 `HTTPS://EXAMPLE.COM 的数据`。

### gather_basics.py

- 作用：gather 并发与结果保序、create_task 后台任务、gather 与顺序执行耗时对比。
- 运行：`python gather_basics.py`
- 预期输出：① 结果按传入顺序、总耗时约 0.3s；② sleep 0.05 后 B 完成；③ 顺序约 0.8s、并发约 0.2s（耗时数值略有浮动）。

### gather_advanced.py

- 作用：gather 的 return_exceptions、wait 的 FIRST_COMPLETED 取消剩余任务、TaskGroup 结构化并发。
- 运行：`python gather_advanced.py`
- 预期输出：④ B 失败 A/C 成功；⑤ 第一个完成为 fast、取消 2 个 pending；⑥ 结果 `['A -> 0.2s', 'B -> 0.1s', 'C -> 0.15s']`。

### timeout_threads.py

- 作用：wait_for/asyncio.timeout 超时、to_thread 并发运行阻塞函数、run_in_executor 在线程池与进程池运行。
- 运行：`python timeout_threads.py`
- 预期输出：① 两种写法都打印超时；② 总耗时约 0.3s；③ 线程池与进程池结果均为 `499999500000`。

### async_tcp.py

- 作用：在 `127.0.0.1` 随机端口启动临时回声服务器，并发发 3 个客户端请求。
- 运行：`python async_tcp.py`
- 预期输出：打印服务器端口及三条 `回声: hello/world/asyncio`（返回顺序不固定），结束后服务器自动关闭。
