"""itertools 无穷迭代器 —— count / cycle / repeat

Python 3.12。
运行: python 01_infinite.py

无穷迭代器永不 StopIteration——必须配合 islice / takewhile / break 截断。
它们全是惰性的，不占内存。

演示：
  ① count(start, step)：等差数列（无穷）
  ② cycle(iterable)：无限循环序列
  ③ repeat(object, times)：重复固定值
  ④ 配合 islice 截断
  ⑤ 实际场景：带序号的无穷 ID 生成器
  ⑥ 实际场景：轮询调度（Round-Robin）

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-④ infinite_basics.py
  ⑤-⑥ infinite_scenarios.py
"""
import infinite_basics
import infinite_scenarios


if __name__ == "__main__":
    infinite_basics.main()
    infinite_scenarios.main()
