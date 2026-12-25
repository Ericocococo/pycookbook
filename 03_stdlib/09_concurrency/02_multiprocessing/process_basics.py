"""multiprocessing —— Process 基础：创建、进程隔离与返回值

标准库。Python 3.12。
运行: python process_basics.py（也可由 01_process.py 顺序调用）

线程共享内存，进程拥有独立内存空间。
进程能真正并行利用多核（绕过 GIL），适合 CPU 密集型任务。

Windows 注意：multiprocessing 在 Windows 用 spawn 方式创建进程，
子进程的 target 函数必须定义在模块级别（才能被 pickle），
并由 if __name__ == "__main__": 保护入口，否则子进程会无限递归导入。

演示：
  ① Process 基础：创建 / start / join
  ② 进程隔离：子进程修改变量不影响父进程
  ③ 传参与返回值
"""
import multiprocessing
import os
import time


counter = 0   # 父进程的变量（子进程有独立内存副本）


def _basic_worker(name):
    """demo01 的子进程目标：打印 PID 后短暂休眠"""
    print(f"  [{name}] PID={os.getpid()}, 开始")
    time.sleep(0.2)
    print(f"  [{name}] 结束")


def demo01_basic():
    """① Process 基础

    API 和 threading.Thread 几乎相同：
      target  子进程执行的函数
      args    位置参数元组
      start() 启动子进程
      join()  等待子进程结束
    """
    print("① Process 基础")

    p1 = multiprocessing.Process(target=_basic_worker, args=("进程A",))
    p2 = multiprocessing.Process(target=_basic_worker, args=("进程B",))

    p1.start()
    p2.start()
    print(f"  父进程 PID={os.getpid()}")
    p1.join()
    p2.join()
    print("  所有子进程结束")


def _modify_counter():
    """demo02 的子进程目标：修改子进程自己的 counter 副本"""
    global counter          # 子进程有自己的 counter 副本
    counter = 9999
    print(f"  [子进程] counter = {counter}（子进程内部）")


def demo02_isolation():
    """② 进程隔离：子进程修改不影响父进程

    线程共享内存，子线程修改变量父线程能看到。
    进程有独立内存，子进程修改变量父进程看不到（彻底隔离）。

    这是进程比线程更安全的原因，也是进程间必须用 Queue/Pipe 通信的原因。
    """
    print("\n② 进程隔离")

    p = multiprocessing.Process(target=_modify_counter)
    p.start()
    p.join()
    print(f"  [父进程] counter = {counter}（子进程修改无效，仍是 0）")


def _square(x):
    """计算平方，供 demo03 使用（必须定义在模块级别，Windows 才能 pickle）"""
    return x * x


def _put_square(x, q):
    """demo03 的子进程目标：计算平方并放入队列"""
    q.put(_square(x))


def demo03_return_value():
    """③ 进程无法直接返回值

    子进程的 return 值父进程拿不到（独立内存）。
    需要通过 multiprocessing.Queue / Pipe / Value 传回结果。
    """
    print("\n③ 返回值（用 Queue 传递）")

    result_q = multiprocessing.Queue()

    processes = [multiprocessing.Process(target=_put_square, args=(i, result_q))
                 for i in range(5)]
    for p in processes:
        p.start()
    for p in processes:
        p.join()

    results = []
    while not result_q.empty():
        results.append(result_q.get())
    print("  结果:", sorted(results))


def main():
    """顺序运行本阶段全部 demo"""
    demo01_basic()
    demo02_isolation()
    demo03_return_value()


if __name__ == "__main__":
    main()
