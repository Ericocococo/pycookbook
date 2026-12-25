"""lambda —— 匿名函数

Python 3.12。
运行: python 02_lambda.py

lambda 语法：lambda 参数: 表达式
只能是单个表达式，不能有语句（赋值、for、if-else语句等）。
主要价值：在 key= / 回调 等需要"临时函数"的场合，省去命名一个单行函数的仪式感。

演示：
  ① 语法与等价的 def
  ② 适用场景：sorted / map / filter key 函数
  ③ 适用场景：回调与事件驱动
  ④ 不适用：复杂逻辑用 def 更清晰
  ⑤ 经典陷阱：lambda 捕获变量（循环里的坑）

阶段模块：
  lambda_basics.py   → ①②③
  lambda_pitfalls.py → ④⑤
"""

import lambda_basics
import lambda_pitfalls


if __name__ == "__main__":
    lambda_basics.main()
    lambda_pitfalls.main()
