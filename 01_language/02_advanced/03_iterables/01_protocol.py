"""迭代协议 —— Iterable / Iterator / __iter__ / __next__

Python 3.12。
运行: python 01_protocol.py

for 循环的本质是两次协议调用：
  1. iter(obj)  → 调用 obj.__iter__()，得到迭代器
  2. next(it)   → 重复调用 it.__next__()，直到 StopIteration

演示：
  ① for 循环等价展开（手动 iter/next）
  ② 手写迭代器类（__iter__ + __next__）
  ③ 可迭代对象 vs 迭代器的区别
  ④ 用 collections.abc 做类型检查
  ⑤ 实际场景：分块读取大文件
"""

# 阶段模块：①② 在 protocol_basics.py，③④⑤ 在 protocol_iterable.py
import protocol_basics
import protocol_iterable


if __name__ == "__main__":
    protocol_basics.main()
    protocol_iterable.main()
