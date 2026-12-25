"""functools.singledispatch —— 泛函数（按类型分发）

Python 3.12。
运行: python 05_singledispatch.py

singledispatch：根据第一个参数的类型，选择不同的函数实现。
类似于静态语言的函数重载，但在运行时根据类型动态分发。

演示：
  ① 基本用法：register + dispatch
  ② 多类型注册：一次注册多个类型
  ③ singledispatchmethod：用于类方法
  ④ dispatch()：手动查询分发函数
  ⑤ 实际场景 A：JSON 序列化自定义类型
  ⑥ 实际场景 B：通用处理器（替代 isinstance 链）

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-② singledispatch_basics.py（提供泛函数 process）
  ③-④ singledispatch_method.py
  ⑤-⑥ singledispatch_scenarios.py
"""
import singledispatch_basics
import singledispatch_method
import singledispatch_scenarios


if __name__ == "__main__":
    singledispatch_basics.main()
    singledispatch_method.main()
    singledispatch_scenarios.main()
