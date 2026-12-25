"""无参装饰器 —— @deco 基本形式

Python 3.12。
运行: python 04_decorator.py

装饰器：接收函数并返回新函数的高阶函数。
@deco 是语法糖，等价于 func = deco(func)。
配合 @wraps 保留原函数的 __name__ / __doc__ / __annotations__ 等元信息。

演示：
  ① 装饰器本质：手动等价写法
  ② @wraps：保留函数元信息（为什么必须加）
  ③ 实用 demo A：计时器
  ④ 实用 demo B：日志
  ⑤ 实用 demo C：重试（含异常处理）
  ⑥ 堆叠多个装饰器的执行顺序

阶段模块：
  decorator_basics.py    → ①②③
  decorator_practical.py → ④⑤
  decorator_stacking.py  → ⑥
"""

import decorator_basics
import decorator_practical
import decorator_stacking


if __name__ == "__main__":
    decorator_basics.main()
    decorator_practical.main()
    decorator_stacking.main()
