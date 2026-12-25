"""@contextmanager —— 用生成器实现上下文管理器

Python 3.12。
运行: python 02_contextmanager.py

@contextmanager 把一个"yield 一次的生成器函数"转变为上下文管理器：
  yield 之前的代码 = __enter__
  yield 的值       = as 变量的值
  yield 之后的代码 = __exit__（在 finally 里保证执行）

演示：
  ① 最简 @contextmanager
  ② yield 之前/之后的执行顺序
  ③ 正确处理异常（try/finally vs try/except/yield）
  ④ @contextmanager 与 class 写法对比
  ⑤ 实际场景 A：临时改变工作目录
  ⑥ 实际场景 B：计时器（可重用）
  ⑦ 实际场景 C：临时 mock 补丁

阶段模块：
  contextmanager_basics.py   → ①②③
  contextmanager_advanced.py → ④⑤⑥⑦
"""

import contextmanager_basics
import contextmanager_advanced


if __name__ == "__main__":
    contextmanager_basics.main()
    contextmanager_advanced.main()
