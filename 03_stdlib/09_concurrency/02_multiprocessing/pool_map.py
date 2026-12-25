"""multiprocessing —— Pool 基础：map / starmap

标准库。Python 3.12。
运行: python pool_map.py（也可由 02_pool.py 顺序调用）

Pool 管理一组工作进程，避免频繁创建/销毁进程的开销。
把任务分发给工作进程，收集结果。

演示：
  ① map：最常用，把函数映射到列表
  ② starmap：多参数版 map
"""
import multiprocessing
import time


def square(x):
    """计算平方（必须在模块级定义，Pool 需要 pickle 传给子进程）"""
    return x * x


def slow_square(x):
    """慢速平方，模拟耗时任务"""
    time.sleep(0.1)
    return x * x


def add(x, y):
    """两数相加，供 starmap 演示"""
    return x + y


def demo01_map():
    """① Pool.map：最常用，同步阻塞直到所有结果返回

    map(func, iterable) 等价于 list(map(func, iterable))，
    但任务分发给多个进程并行执行，最后按原顺序返回结果列表。
    """
    print("① Pool.map")

    with multiprocessing.Pool(processes=4) as pool:
        results = pool.map(square, range(10))
    print("  结果:", results)

    # 对比串行速度（slow_square 每次 sleep 0.1s）
    tasks = list(range(8))

    t0 = time.perf_counter()
    serial = [slow_square(x) for x in tasks]
    serial_t = time.perf_counter() - t0

    t0 = time.perf_counter()
    with multiprocessing.Pool(4) as pool:
        parallel = pool.map(slow_square, tasks)
    parallel_t = time.perf_counter() - t0

    print(f"  串行 {len(tasks)} 个任务: {serial_t:.2f}s")
    print(f"  进程池({4}个) {len(tasks)} 个任务: {parallel_t:.2f}s")


def demo02_starmap():
    """② Pool.starmap：多参数版 map

    map 只支持单参数函数（iterable 的每个元素作为唯一参数）。
    starmap 接受参数元组列表，把元组解包传给函数。
    """
    print("\n② Pool.starmap（多参数）")

    args = [(1, 2), (3, 4), (5, 6), (7, 8)]
    with multiprocessing.Pool(4) as pool:
        results = pool.starmap(add, args)
    print("  结果:", results)   # [3, 7, 11, 15]


def main():
    """顺序运行本阶段全部 demo"""
    demo01_map()
    demo02_starmap()


if __name__ == "__main__":
    main()
