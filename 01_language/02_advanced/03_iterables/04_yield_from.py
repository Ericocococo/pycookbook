"""yield from —— 委托生成器与双向透传

Python 3.12。
运行: python 04_yield_from.py

yield from <expr> 做了三件事：
  1. 把 <expr> 的每个值原样 yield 给外层调用方（等同于 for x in expr: yield x）
  2. 透传 send() 进来的值到子生成器
  3. 子生成器 return 的值成为 yield from 表达式本身的值

演示：
  ① 替代 for-yield 循环
  ② 透传 send() 值
  ③ 透传 return 值（StopIteration.value）
  ④ 透传 throw()
  ⑤ 实际场景：树形结构扁平化
  ⑥ 实际场景：生成器协程链
"""

# 阶段模块：①②③ 在 yield_from_basics.py，④⑤⑥ 在 yield_from_advanced.py
import yield_from_basics
import yield_from_advanced


if __name__ == "__main__":
    yield_from_basics.main()
    yield_from_advanced.main()
