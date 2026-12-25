"""multiprocessing —— 共享内存：Value / Array / Manager

标准库。Python 3.12。
运行: python 04_shared_memory.py

进程默认内存隔离。需要共享状态时有三种方案：
  Value / Array   低级共享内存，速度快，只支持简单类型
  Manager         高级，支持 list/dict/Queue 等，但有网络序列化开销
  SharedMemory    Python 3.8+，原始字节共享，最高效（配合 numpy 使用）

演示：
  ① Value：共享单个数值
  ② Array：共享数组
  ③ Manager：共享 list / dict
  ④ 共享内存注意：加锁保护

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-② shared_value_array.py
  ③-④ shared_manager_raw.py
"""
import shared_value_array
import shared_manager_raw


if __name__ == "__main__":
    shared_value_array.main()
    shared_manager_raw.main()
