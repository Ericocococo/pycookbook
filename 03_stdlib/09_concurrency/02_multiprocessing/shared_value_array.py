"""multiprocessing —— 共享内存基础：Value / Array

标准库。Python 3.12。
运行: python shared_value_array.py（也可由 04_shared_memory.py 顺序调用）

进程默认内存隔离。低级共享内存速度快，只支持简单类型：
  Value   共享单个数值
  Array   共享数组

Windows 注意：子进程的 target 函数必须定义在模块级别（才能被 pickle）。

演示：
  ① Value：共享单个数值
  ② Array：共享数组
"""
import multiprocessing


def _increment_value(val, lock, n):
    """给共享 Value 加 n 次 1，供演示用"""
    for _ in range(n):
        with lock:
            val.value += 1


def _unsafe_inc(v):
    """不加锁地累加共享 Value，供 demo01 复现竞态条件"""
    for _ in range(1000):
        v.value += 1


def demo01_value():
    """① Value：共享单个数值

    术语：
      Value(typecode, init)  创建共享数值
        typecode  C 类型代码：'i'=int, 'd'=double, 'b'=byte...
        init      初始值
      val.value   读写共享值

    不加锁时有竞态条件（和线程一样）。
    Value 内置了一把 Lock：val.get_lock()，也可以传自己的 lock。
    """
    print("① Value 共享数值")

    # 不加锁（可能出现竞态条件）
    val = multiprocessing.Value('i', 0)
    procs = [multiprocessing.Process(target=lambda: [setattr(val, 'value', val.value + 1) for _ in range(1000)])
             for _ in range(4)]
    # 实际上 lambda 和 setattr 方式在这里有点复杂，改用函数

    val2 = multiprocessing.Value('i', 0)
    procs = [multiprocessing.Process(target=_unsafe_inc, args=(val2,)) for _ in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    print(f"  不加锁，期望 4000，实际: {val2.value}（可能小于期望）")

    # 加锁
    val3 = multiprocessing.Value('i', 0)
    lock = multiprocessing.Lock()
    procs = [multiprocessing.Process(target=_increment_value, args=(val3, lock, 1000))
             for _ in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    print(f"  加锁后，期望 4000，实际: {val3.value}")


def _fill_array(arr, start, val):
    """填充数组，供演示用"""
    for i in range(start, start + 3):
        arr[i] = val


def demo02_array():
    """② Array：共享数组

    Array(typecode, size_or_init) 创建共享数组。
    可以像列表一样用下标访问，支持切片。
    """
    print("\n② Array 共享数组")

    arr = multiprocessing.Array('i', 6)   # 6个整数的共享数组，初始为 0

    procs = [
        multiprocessing.Process(target=_fill_array, args=(arr, 0, 111)),
        multiprocessing.Process(target=_fill_array, args=(arr, 3, 222)),
    ]
    for p in procs:
        p.start()
    for p in procs:
        p.join()

    print(f"  共享数组: {list(arr)}")   # [111, 111, 111, 222, 222, 222]


def main():
    """顺序运行本阶段全部 demo"""
    demo01_value()
    demo02_array()


if __name__ == "__main__":
    main()
