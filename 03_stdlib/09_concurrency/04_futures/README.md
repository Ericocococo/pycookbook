# concurrent.futures —— 线程池与进程池

标准库 `concurrent.futures` 高层并发封装，演示统一接口下的线程池、进程池与 Future 控制。概念与选型见[并发 README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_thread_pool.py](01_thread_pool.py) | ThreadPoolExecutor 的 submit、map、Future 状态与回调、with 上下文管理，以及并发下载模拟 |
| [02_process_pool.py](02_process_pool.py) | ProcessPoolExecutor 基础用法、CPU 密集加速效果、不可 pickle 的参数坑与 initializer 初始化钩子 |
| [03_as_completed.py](03_as_completed.py) | as_completed 先完成先处理、wait 等待条件、超时处理、取消 Future，以及带重试的并发任务 |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
cd 03_stdlib/09_concurrency/04_futures
python 01_thread_pool.py
python 02_process_pool.py
python 03_as_completed.py
```

注意：进程池在 Windows 下使用 spawn，启动开销较大，轻量任务可能慢于线程池。
