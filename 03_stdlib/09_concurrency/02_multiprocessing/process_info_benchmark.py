"""multiprocessing —— 进程信息与 CPU 密集任务性能对比

标准库。Python 3.12。
运行: python process_info_benchmark.py（也可由 01_process.py 顺序调用）

演示：
  ④ 进程 ID 与信息
  ⑤ 对比线程：CPU 密集任务下的速度差异
"""
import multiprocessing
import os
import time


def _show_process_info(name):
    """demo04 的子进程目标：打印当前进程的 name / pid / ppid"""
    p = multiprocessing.current_process()
    print(f"  [{name}] name={p.name}, pid={p.pid}, ppid={os.getppid()}")


def demo04_process_info():
    """④ 进程信息"""
    print("\n④ 进程信息")

    processes = [multiprocessing.Process(target=_show_process_info, args=(f"子进程{i}",),
                                          name=f"Worker-{i}")
                 for i in range(3)]
    for p in processes:
        p.start()
    for p in processes:
        p.join()


def _cpu_task(n):
    """CPU 密集型任务：计算 n 的阶乘，供 demo05 使用"""
    result = 1
    for i in range(1, n + 1):
        result *= i
    return result


def demo05_vs_thread():
    """⑤ 进程 vs 线程：CPU 密集任务速度对比

    CPU 密集任务：多进程能真正并行（多核），多线程因 GIL 只能单核串行。
    IO 密集任务：多线程够用，进程的启动开销反而是负担。
    """
    print("\n⑤ CPU 密集任务：进程 vs 线程速度对比")
    import threading

    tasks = [500000] * 4

    # 串行
    t0 = time.perf_counter()
    for n in tasks:
        _cpu_task(n)
    serial_time = time.perf_counter() - t0

    # 多线程（GIL 限制，实际串行）
    t0 = time.perf_counter()
    threads = [threading.Thread(target=_cpu_task, args=(n,)) for n in tasks]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    thread_time = time.perf_counter() - t0

    # 多进程（真正并行）
    t0 = time.perf_counter()
    procs = [multiprocessing.Process(target=_cpu_task, args=(n,)) for n in tasks]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    proc_time = time.perf_counter() - t0

    print(f"  串行:   {serial_time:.3f}s")
    print(f"  多线程: {thread_time:.3f}s（GIL 限制，接近串行）")
    print(f"  多进程: {proc_time:.3f}s（多核并行，更快）")


def main():
    """顺序运行本阶段全部 demo"""
    demo04_process_info()
    demo05_vs_thread()


if __name__ == "__main__":
    main()
