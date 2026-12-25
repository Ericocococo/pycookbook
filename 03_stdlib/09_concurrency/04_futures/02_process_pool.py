"""concurrent.futures —— ProcessPoolExecutor

标准库。Python 3.12。
运行: python 02_process_pool.py

ProcessPoolExecutor 与 ThreadPoolExecutor 接口完全相同，
区别是任务在独立进程中执行，可以真正利用多核。

适合：CPU 密集型任务（数值计算、图像处理、加密等）。
注意：
  - 函数和参数必须可 pickle（不能是 lambda、嵌套函数）
  - Windows 必须在 if __name__ == "__main__": 下运行
  - 进程启动有开销，任务太轻反而比线程慢

演示：
  ① 基础用法（与 ThreadPoolExecutor 对比）
  ② CPU 密集任务加速效果
  ③ 不可 pickle 的坑
  ④ initializer：进程初始化钩子

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-② process_pool_basics.py（提供 count_primes 等任务函数）
  ③-④ process_pool_advanced.py
"""
import process_pool_basics
import process_pool_advanced


if __name__ == "__main__":
    process_pool_basics.main()
    process_pool_advanced.main()
