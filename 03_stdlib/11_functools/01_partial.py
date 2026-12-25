"""functools.partial —— 偏函数，固定部分参数

Python 3.12。
运行: python 01_partial.py

partial(func, *args, **kwargs) 返回一个新的可调用对象，
调用时会把预先绑定的参数与新传入的参数合并。

演示：
  ① 基本用法：固定位置参数 / 关键字参数
  ② partial 对象的属性：func / args / keywords
  ③ partial vs lambda vs def 三种等价写法
  ④ 固定关键字参数（常见场景）
  ⑤ 实际场景 A：预配置请求函数
  ⑥ 实际场景 B：批量生成专用函数
  ⑦ partialmethod：用于类方法

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-④ partial_basics.py
  ⑤-⑦ partial_scenarios.py
"""
import partial_basics
import partial_scenarios


if __name__ == "__main__":
    partial_basics.main()
    partial_scenarios.main()
