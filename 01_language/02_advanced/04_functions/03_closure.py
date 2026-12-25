"""闭包 —— 自由变量捕获 / nonlocal / 工厂模式

Python 3.12。
运行: python 03_closure.py

闭包：内层函数引用了外层函数中的变量，即使外层函数已返回，那个变量依然存活。
"自由变量"指既不是内层函数的局部变量、也不是全局变量的那些变量。

演示：
  ① 最简闭包：自由变量捕获
  ② __closure__ 与 cell 对象：查看闭包捕获的值
  ③ nonlocal：在闭包内赋值自由变量
  ④ 工厂模式：生成专用函数
  ⑤ 经典陷阱：循环里的闭包（与 lambda 同款坑）
  ⑥ 闭包 vs 类：什么时候各自更合适

阶段模块：
  closure_basics.py   → ①②③
  closure_patterns.py → ④⑤⑥
"""

import closure_basics
import closure_patterns


if __name__ == "__main__":
    closure_basics.main()
    closure_patterns.main()
