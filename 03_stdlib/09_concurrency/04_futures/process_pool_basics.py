"""concurrent.futures —— ProcessPoolExecutor 基础

标准库。Python 3.12。
运行: python process_pool_basics.py（也可由 02_process_pool.py 顺序调用）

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
"""
import concurrent.futures
import time
import math


def is_prime(n):
    """判断是否是质数（CPU 密集）"""
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True


def count_primes(limit):
    """统计 [2, limit] 内的质数个数"""
    return sum(1 for n in range(2, limit) if is_prime(n))


def demo01_basic():
    """① 基础用法：和 ThreadPoolExecutor 接口完全相同"""
    print("① ProcessPoolExecutor 基础")

    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(count_primes, 10000) for _ in range(4)]
        results = [f.result() for f in futures]
    print(f"  每段 [2,10000) 的质数数: {results}")
    print(f"  （都是 {results[0]}，四个进程各自独立计算）")


def demo02_speedup():
    """② CPU 密集任务：进程池 vs 线程池 vs 串行

    CPU 密集任务：
      - 串行：单核，一个接一个
      - 线程池：多线程，但 GIL 限制，实际还是单核串行
      - 进程池：多进程，真正多核并行，速度提升明显
    """
    print("\n② CPU 密集加速效果对比")

    tasks = [500000] * 4   # 4 个相同任务

    # 串行
    t0 = time.perf_counter()
    for n in tasks:
        count_primes(n)
    serial_t = time.perf_counter() - t0

    # 线程池（GIL 限制，实际和串行差不多）
    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        list(ex.map(count_primes, tasks))
    thread_t = time.perf_counter() - t0

    # 进程池（真正并行）
    t0 = time.perf_counter()
    with concurrent.futures.ProcessPoolExecutor(4) as ex:
        list(ex.map(count_primes, tasks))
    proc_t = time.perf_counter() - t0

    print(f"  串行:   {serial_t:.2f}s")
    print(f"  线程池: {thread_t:.2f}s（GIL 限制，接近串行）")
    print(f"  进程池: {proc_t:.2f}s（多核并行，约 {serial_t/proc_t:.1f}x 加速）")


def main():
    """顺序运行本阶段全部 demo"""
    demo01_basic()
    demo02_speedup()


if __name__ == "__main__":
    main()
