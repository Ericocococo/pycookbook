"""带参装饰器 —— 三层嵌套 / 可选参数

Python 3.12。
运行: python 05_decorator_args.py

带参装饰器比无参多一层：
  outer(param) → decorator(func) → wrapper(*a, **kw)

调用链：
  @repeat(3)
  def hello(): ...
  等价于：hello = repeat(3)(hello)

演示：
  ① 三层嵌套：最基本的带参装饰器
  ② 实用 demo A：带参重试（可配置次数和延迟）
  ③ 实用 demo B：权限控制
  ④ 实用 demo C：缓存（简化版，理解 functools.lru_cache 的原理）
  ⑤ 可选参数装饰器：@deco 和 @deco() 都能用

阶段模块：
  decorator_args_basics.py   → ①②
  decorator_args_patterns.py → ③④
  decorator_args_optional.py → ⑤
"""

import decorator_args_basics
import decorator_args_patterns
import decorator_args_optional


if __name__ == "__main__":
    decorator_args_basics.main()
    decorator_args_patterns.main()
    decorator_args_optional.main()
