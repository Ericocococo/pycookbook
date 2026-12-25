"""functools.reduce —— 归约为单个值

Python 3.12。
运行: python 04_reduce.py

reduce(func, iterable[, initializer])：
  从左到右把 iterable 用 func 两两归约为一个值。
  reduce(f, [a, b, c, d]) = f(f(f(a, b), c), d)

与 itertools.accumulate 的区别：
  reduce   → 只返回最终值（一个值）
  accumulate → 返回所有中间值的序列（惰性）

演示：
  ① 手动等价展开
  ② initializer 的作用
  ③ 配合 operator 模块（避免 lambda）
  ④ reduce vs accumulate 对比
  ⑤ 实际场景 A：嵌套字典安全取值
  ⑥ 实际场景 B：合并多个字典
  ⑦ 实际场景 C：函数组合（compose）

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-④ reduce_basics.py
  ⑤-⑦ reduce_scenarios.py
"""
import reduce_basics
import reduce_scenarios


if __name__ == "__main__":
    reduce_basics.main()
    reduce_scenarios.main()
