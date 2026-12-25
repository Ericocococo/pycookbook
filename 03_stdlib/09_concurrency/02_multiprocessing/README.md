# multiprocessing —— 多进程与进程间通信

标准库 `multiprocessing` 配方，演示绕过 GIL 的多进程执行、进程池与进程间数据交换。概念与选型见[并发 README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_process.py](01_process.py) | Process 创建与 start/join、进程隔离、传参与返回值、进程 ID，以及 CPU 密集任务下与线程的耗时对比 |
| [02_pool.py](02_pool.py) | Pool 的 map、starmap、apply_async、imap、imap_unordered 与 with Pool 上下文管理 |
| [03_queue_pipe.py](03_queue_pipe.py) | Queue 进程间传值与生产者-消费者、Pipe 单向与双向通信 |
| [04_shared_memory.py](04_shared_memory.py) | Value 共享数值、Array 共享数组、Manager 共享 list/dict、SharedMemory 原始共享内存块，以及共享内存加锁保护 |
| [process_basics.py](process_basics.py) | 阶段模块（可单独运行）：`01_process.py` 的①-③，Process 创建、进程隔离与 Queue 返回值 |
| [process_info_benchmark.py](process_info_benchmark.py) | 阶段模块（可单独运行）：`01_process.py` 的④-⑤，进程信息与 CPU 密集任务进程/线程耗时对比 |
| [pool_map.py](pool_map.py) | 阶段模块（可单独运行）：`02_pool.py` 的①-②，Pool.map 与 starmap；提供 `square`/`slow_square`/`add` |
| [pool_async.py](pool_async.py) | 阶段模块（可单独运行）：`02_pool.py` 的③-⑤，apply_async、imap/imap_unordered 与 with Pool |
| [queue_ipc.py](queue_ipc.py) | 阶段模块（可单独运行）：`03_queue_pipe.py` 的①-②，Queue 传值与多进程生产者-消费者 |
| [pipe_ipc.py](pipe_ipc.py) | 阶段模块（可单独运行）：`03_queue_pipe.py` 的③-④，Pipe 基础与双向乒乓通信 |
| [shared_value_array.py](shared_value_array.py) | 阶段模块（可单独运行）：`04_shared_memory.py` 的①-②，Value 与 Array |
| [shared_manager_raw.py](shared_manager_raw.py) | 阶段模块（可单独运行）：`04_shared_memory.py` 的③-④，Manager 与 SharedMemory |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
cd 03_stdlib/09_concurrency/02_multiprocessing
# 入口脚本（按原顺序调用各阶段模块）
python 01_process.py
python 02_pool.py
python 03_queue_pipe.py
python 04_shared_memory.py
# 阶段模块（可单独运行）
python process_basics.py
python process_info_benchmark.py
python pool_map.py
python pool_async.py
python queue_ipc.py
python pipe_ipc.py
python shared_value_array.py
python shared_manager_raw.py
```

注意：Windows 下 `multiprocessing` 采用 spawn 启动进程，脚本已内置 `if __name__ == "__main__":` 入口，需作为脚本直接运行。
入口与阶段模块的子进程 target 均为模块级函数（可被 pickle），因此阶段模块也可单独运行。

### process_basics.py

- 作用：Process 创建/start/join、进程内存隔离、子进程结果经 Queue 传回父进程。
- 运行：`python process_basics.py`
- 预期输出：两个子进程各打印 PID 与开始/结束；② 子进程 counter=9999、父进程仍为 0；③ 排序后结果 `[0, 1, 4, 9, 16]`（子进程输出先后不固定）。

### process_info_benchmark.py

- 作用：打印当前进程 name/pid/ppid，并对比串行、多线程、多进程执行 CPU 密集任务的耗时。
- 运行：`python process_info_benchmark.py`
- 预期输出：④ 三个子进程的 `Worker-i` 信息；⑤ 串行/多线程/多进程三行耗时（具体数值随机器变化，含 4 次 500000 阶乘计算，运行时间较长）。

### pool_map.py

- 作用：Pool.map 映射并对比串行耗时，Pool.starmap 解包多参数。
- 运行：`python pool_map.py`
- 预期输出：map 结果 `[0, 1, 4, 9, 16, 25, 36, 49, 64, 81]`；starmap 结果 `[3, 7, 11, 15]`；耗时随机器变化。

### pool_async.py

- 作用：apply_async 异步提交与回调、imap/imap_unordered、with Pool 与手动 close/join。
- 运行：`python pool_async.py`
- 预期输出：apply_async 结果 `[0, 1, 4, 9, 16, 25]`、回调收集 `[0, 1, 4, 9]`；imap 保序、imap_unordered 顺序不固定；with Pool `[1, 4, 9]`、手动管理 `[16, 25, 36]`。

### queue_ipc.py

- 作用：multiprocessing.Queue 跨进程传值与结束信号、3 个 worker 的多进程生产者-消费者。
- 运行：`python queue_ipc.py`
- 预期输出：① 放入/取出 0..4 后退出；② 排序后结果 `[0, 1, 4, 9, 16, 25, 36, 49, 64]`（生产/消费日志交错顺序不固定）。

### pipe_ipc.py

- 作用：Pipe 单向请求-回复与双向 ping-pong 通信。
- 运行：`python pipe_ipc.py`
- 预期输出：③ 子进程收到问候、父进程收到 `回复: 你好，子进程`；④ 三轮 `父进程消息i` / `子进程回应i`。

### shared_value_array.py

- 作用：Value 不加锁复现竞态、加锁保护，以及 Array 由两个进程分别填充前后半段。
- 运行：`python shared_value_array.py`
- 预期输出：① 不加锁结果可能小于 4000，加锁固定 4000；② 共享数组 `[111, 111, 111, 222, 222, 222]`。

### shared_manager_raw.py

- 作用：Manager 共享 list/dict，以及 SharedMemory 原始字节块写入与读取。
- 运行：`python shared_manager_raw.py`
- 预期输出：③ 共享 list 为 0..4 排序结果、共享 dict 4 个 key；④ `SharedMemory 读取: [100, 200, 300, 400]`。
