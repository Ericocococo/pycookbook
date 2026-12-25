"""multiprocessing —— 高级共享：Manager 与 SharedMemory

标准库。Python 3.12。
运行: python shared_manager_raw.py（也可由 04_shared_memory.py 顺序调用）

演示：
  ③ Manager：共享 list / dict
  ④ 共享内存注意：加锁保护
"""
import multiprocessing
import struct
import time

from multiprocessing import shared_memory


def _append_to_list(lst, value):
    """向 Manager list 追加元素"""
    lst.append(value)
    time.sleep(0.01)


def _update_dict(d, key, value):
    """向 Manager dict 写入键值"""
    d[key] = value


def demo03_manager():
    """③ Manager：支持高级数据结构

    Manager 启动一个单独的管理进程，其他进程通过代理对象操作。
    支持：list、dict、Queue、Lock、Event、Semaphore、Value、Array、Namespace

    优点：支持复杂数据结构，API 友好
    缺点：每次操作都要跨进程序列化，比 Value/Array 慢
    """
    print("\n③ Manager 共享 list / dict")

    with multiprocessing.Manager() as manager:
        # 共享 list
        shared_list = manager.list()
        procs = [multiprocessing.Process(target=_append_to_list, args=(shared_list, i))
                 for i in range(5)]
        for p in procs:
            p.start()
        for p in procs:
            p.join()
        print(f"  共享 list: {sorted(shared_list)}")

        # 共享 dict
        shared_dict = manager.dict()
        procs = [multiprocessing.Process(target=_update_dict, args=(shared_dict, f"key{i}", i * 10))
                 for i in range(4)]
        for p in procs:
            p.start()
        for p in procs:
            p.join()
        print(f"  共享 dict: {dict(shared_dict)}")


def _shm_writer(shm_name):
    """demo04 的子进程目标：按名称打开共享内存块并写入 4 个整数"""
    shm = shared_memory.SharedMemory(name=shm_name)
    for i in range(4):
        struct.pack_into('i', shm.buf, i * 4, (i + 1) * 100)
    shm.close()


def demo04_shared_memory_raw():
    """④ SharedMemory（Python 3.8+）：原始共享内存块

    最高效的共享方式，直接操作字节，适合配合 numpy 数组使用。
    不会自动序列化，需要手动处理数据格式。
    """
    print("\n④ SharedMemory 原始共享内存")

    # 创建 4 个 int（每个 4 字节）的共享内存块
    shm = shared_memory.SharedMemory(create=True, size=4 * 4)

    p = multiprocessing.Process(target=_shm_writer, args=(shm.name,))
    p.start()
    p.join()

    # 父进程读取
    values = [struct.unpack_from('i', shm.buf, i * 4)[0] for i in range(4)]
    print(f"  SharedMemory 读取: {values}")   # [100, 200, 300, 400]

    shm.close()
    shm.unlink()   # 必须显式释放


def main():
    """顺序运行本阶段全部 demo"""
    demo03_manager()
    demo04_shared_memory_raw()


if __name__ == "__main__":
    main()
