"""对象表示 —— repr / str / ascii / __repr__ / __str__

Python 3.12。
运行: python 01_repr_str.py

repr 和 str 是两种"把对象变成字符串"的方式，用途不同：
  str(obj)   → 给人看的，友好，可读
  repr(obj)  → 给开发者看的，精确，通常可以 eval 还原

演示：
  ① str vs repr 的区别
  ② ascii()：非 ASCII 字符用 \\uXXXX 转义
  ③ 自定义类实现 __str__ 和 __repr__
  ④ f-string 里的 !s / !r / !a 转换符
  ⑤ repr 在调试中的价值

学习阶段：
  ①–③ 基础区别 / ascii / 自定义类 → repr_basics.py
  ④–⑤ f-string 转换符 / repr 调试 → repr_debug.py
"""
import repr_basics
import repr_debug


if __name__ == "__main__":
    repr_basics.main()
    repr_debug.main()
