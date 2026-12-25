"""类装饰器 —— __call__ / 装饰类自身

Python 3.12。
运行: python 06_class_decorator.py

类装饰器有两种含义：
  A. 用类实现装饰器（类替代闭包，__init__ 接收函数，__call__ 包装调用）
  B. 装饰器作用于类（接收类，返回修改后的类）

演示：
  ① 类实现装饰器（无参）
  ② 类实现带参装饰器
  ③ 类装饰器 vs 函数装饰器的区别（__get__ / 方法绑定问题）
  ④ 装饰类自身 A：自动添加 __repr__
  ⑤ 装饰类自身 B：单例模式
  ⑥ 装饰类自身 C：注册插件

阶段模块：
  class_decorator_basics.py  → ①②③
  class_decorator_on_class.py → ④⑤⑥
"""

import class_decorator_basics
import class_decorator_on_class


if __name__ == "__main__":
    class_decorator_basics.main()
    class_decorator_on_class.main()
