"""functools.wraps / update_wrapper —— 装饰器元信息保留

Python 3.12。
运行: python 02_wraps.py

装饰器的核心问题：wrapper 函数把原函数"盖住"了，
导致 __name__ / __doc__ / __annotations__ / __module__ 都变成 wrapper 的。
@wraps(func) 把原函数的这些属性复制过来，让工具链（help、introspection、pytest）能正常工作。

演示：
  ① 不加 @wraps 的问题
  ② @wraps 修复
  ③ @wraps 复制了哪些属性
  ④ __wrapped__：透过装饰器访问原函数
  ⑤ update_wrapper：手动等价写法（用于类装饰器）
  ⑥ 实际场景：inspect.signature 与 @wraps 的配合

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-③ wraps_basics.py
  ④-⑥ wraps_advanced.py
"""
import wraps_basics
import wraps_advanced


if __name__ == "__main__":
    wraps_basics.main()
    wraps_advanced.main()
