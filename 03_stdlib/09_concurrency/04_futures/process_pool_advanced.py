"""concurrent.futures —— ProcessPoolExecutor 进阶：pickle 约束与 initializer

标准库。Python 3.12。
运行: python process_pool_advanced.py（也可由 02_process_pool.py 顺序调用）

复用 process_pool_basics.py 中的 count_primes。

演示：
  ③ 不可 pickle 的坑
  ④ initializer：进程初始化钩子
"""
import concurrent.futures

from process_pool_basics import count_primes


def demo03_pickle_constraint():
    """③ 可 pickle 约束

    ProcessPoolExecutor 用 pickle 把函数和参数传给子进程。
    以下类型不可 pickle，会报 PicklingError：
      - lambda 函数
      - 嵌套（局部）函数
      - 未绑定的方法（在某些情况下）

    解决方案：把函数定义在模块级别（文件顶层）。
    """
    print("\n③ pickle 约束")

    # 正常：模块级函数可以 pickle
    with concurrent.futures.ProcessPoolExecutor(2) as ex:
        results = list(ex.map(count_primes, [10000, 20000]))
    print(f"  模块级函数正常: {results}")

    # 不行：lambda 不可 pickle
    try:
        with concurrent.futures.ProcessPoolExecutor(2) as ex:
            f = ex.submit(lambda x: x * x, 5)   # lambda 不可 pickle
            f.result()
    except Exception as e:
        print(f"  lambda 提交失败: {type(e).__name__}: {e}")


_worker_state = None   # 进程级全局变量


def _init_worker(state):
    """进程初始化函数，每个工作进程启动时调用一次"""
    global _worker_state
    _worker_state = state
    print(f"  [初始化] 进程已初始化，state={state!r}")


def _task_with_state(x):
    """使用进程级状态的任务"""
    return x * _worker_state


def demo04_initializer():
    """④ initializer：进程初始化钩子

    ProcessPoolExecutor(initializer=fn, initargs=(args,))
    每个工作进程启动时调用一次 initializer，
    适合：建立数据库连接、加载模型、初始化昂贵资源。
    """
    print("\n④ initializer 进程初始化")

    with concurrent.futures.ProcessPoolExecutor(
        max_workers=2,
        initializer=_init_worker,
        initargs=("已初始化",),
    ) as ex:
        results = list(ex.map(_task_with_state, [1, 2, 3, 4]))
    print(f"  结果: {results}")


def main():
    """顺序运行本阶段全部 demo"""
    demo03_pickle_constraint()
    demo04_initializer()


if __name__ == "__main__":
    main()
