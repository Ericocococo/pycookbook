"""sys —— 解释器内部机制

标准库。Python 3.12。运行: python 05_internals.py

学习阶段：
  ①–③ 引用计数 / 对象大小 / 递归深度 → internals_memory.py
  ④–⑥ 字符串驻留 / 解释器关闭 / 异常信息 → internals_runtime.py
"""
import internals_memory
import internals_runtime


if __name__ == "__main__":
    internals_memory.main()
    print()
    internals_runtime.main()
