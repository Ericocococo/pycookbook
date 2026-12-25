"""生成器函数 —— yield / send / throw / close

Python 3.12。
运行: python 02_generator_func.py

生成器函数：含有 yield 表达式的函数。
调用它不执行函数体，而是返回一个生成器对象（既是 Iterable 又是 Iterator）。
每次 next() 从上次 yield 处恢复执行，再次遇到 yield 时挂起并返回值。

演示：
  ① 最简生成器 + 执行流程对比
  ② 内存优势：生成器 vs 列表
  ③ send()：向生成器传值（双向通道）
  ④ throw()：向生成器注入异常
  ⑤ close()：提前终止生成器
  ⑥ 实际场景：惰性数据管道
"""

# 阶段模块：①②③ 在 generator_basics.py，④⑤⑥ 在 generator_advanced.py
import generator_basics
import generator_advanced


if __name__ == "__main__":
    generator_basics.main()
    generator_advanced.main()
