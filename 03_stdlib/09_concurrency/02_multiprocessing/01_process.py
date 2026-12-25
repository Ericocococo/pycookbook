"""multiprocessing —— Process 创建与进程隔离

标准库。Python 3.12。
运行: python 01_process.py

线程共享内存，进程拥有独立内存空间。
进程能真正并行利用多核（绕过 GIL），适合 CPU 密集型任务。

Windows 注意：multiprocessing 在 Windows 用 spawn 方式创建进程，
必须在 if __name__ == "__main__": 下启动进程，否则子进程会无限递归导入。

演示：
  ① Process 基础：创建 / start / join
  ② 进程隔离：子进程修改变量不影响父进程
  ③ 传参与返回值
  ④ 进程 ID 与信息
  ⑤ 对比线程：CPU 密集任务下的速度差异

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-③ process_basics.py
  ④-⑤ process_info_benchmark.py
"""
import process_basics
import process_info_benchmark


if __name__ == "__main__":
    process_basics.main()
    process_info_benchmark.main()
