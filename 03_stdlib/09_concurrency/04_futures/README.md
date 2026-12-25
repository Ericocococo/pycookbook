# concurrent.futures —— 线程池与进程池

标准库 `concurrent.futures` 高层并发封装，演示统一接口下的线程池、进程池与 Future 控制。概念与选型见[并发 README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_thread_pool.py](01_thread_pool.py) | ThreadPoolExecutor 的 submit、map、Future 状态与回调、with 上下文管理，以及并发下载模拟 |
| [02_process_pool.py](02_process_pool.py) | ProcessPoolExecutor 基础用法、CPU 密集加速效果、不可 pickle 的参数坑与 initializer 初始化钩子 |
| [03_as_completed.py](03_as_completed.py) | as_completed 先完成先处理、wait 等待条件、超时处理、取消 Future，以及带重试的并发任务 |
| [process_pool_basics.py](process_pool_basics.py) | 阶段模块（可单独运行）：`02_process_pool.py` 的①-②，ProcessPoolExecutor 基础与 CPU 密集加速；提供 `count_primes` |
| [process_pool_advanced.py](process_pool_advanced.py) | 阶段模块（可单独运行）：`02_process_pool.py` 的③-④，pickle 约束与 initializer |
| [as_completed_basics.py](as_completed_basics.py) | 阶段模块（可单独运行）：`03_as_completed.py` 的①-③，as_completed、wait 与超时处理；提供 `fetch`/`fetch_with_error` |
| [future_control.py](future_control.py) | 阶段模块（可单独运行）：`03_as_completed.py` 的④-⑤，取消 Future 与带重试的并发任务 |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
cd 03_stdlib/09_concurrency/04_futures
# 入口脚本（按原顺序调用各阶段模块）
python 01_thread_pool.py
python 02_process_pool.py
python 03_as_completed.py
# 阶段模块（可单独运行）
python process_pool_basics.py
python process_pool_advanced.py
python as_completed_basics.py
python future_control.py
```

注意：进程池在 Windows 下使用 spawn，启动开销较大，轻量任务可能慢于线程池。

### process_pool_basics.py

- 作用：ProcessPoolExecutor 提交任务计算质数个数，并对比串行、线程池、进程池耗时。
- 运行：`python process_pool_basics.py`
- 预期输出：① 四个进程结果均为 `[2,10000)` 的质数个数；② 串行与线程池耗时接近、进程池明显更快（具体数值随机器变化）。

### process_pool_advanced.py

- 作用：演示 lambda 提交触发 pickle 失败，以及 initializer 为每个工作进程初始化状态。
- 运行：`python process_pool_advanced.py`
- 预期输出：③ 模块级函数正常、lambda 提交失败并打印异常类型；④ 两个工作进程各打印一次初始化日志，结果包含 4 个字符串。

### as_completed_basics.py

- 作用：对比 map 与 as_completed 的返回顺序、wait 的 FIRST_COMPLETED/ALL_COMPLETED、as_completed 超时。
- 运行：`python as_completed_basics.py`
- 预期输出：① map 按提交顺序、as_completed 按完成顺序（结果与耗时随机）；② done 数与第一个完成结果（随机）；③ 超时后打印剩余任务未完成。

### future_control.py

- 作用：提交 8 个任务只取消排队中的任务，以及 40% 失败概率下最多重试 2 次的并发任务。
- 运行：`python future_control.py`
- 预期输出：④ 成功取消数量与已完成数量（随调度变化）；⑤ 8 个 api_i 的成功/最终失败结果（随机）。
