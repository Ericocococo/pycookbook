"""高阶函数 —— 函数作为一等对象

Python 3.12。
运行: python 01_higher_order.py

高阶函数：接收函数作为参数，或返回函数作为结果（或两者兼有）。
Python 函数是一等对象——可赋值、可传参、可返回、可放进容器。

演示：
  ① 函数作为参数：map / filter / sorted
  ② 函数作为返回值：工厂模式
  ③ 自定义高阶函数
  ④ 函数列表与分发表
  ⑤ 实际场景：策略模式（替代 if/elif 链）

阶段模块：
  higher_order_basics.py   → ①②
  higher_order_pipeline.py → ③④⑤
"""

import higher_order_basics
import higher_order_pipeline


if __name__ == "__main__":
    higher_order_basics.main()
    higher_order_pipeline.main()
