"""dunder 属性 —— 函数/方法级：__name__ / __defaults__ / __code__ / __annotations__ 等

Python 3.12。运行: python 03_function.py

演示：
  ① __name__ / __qualname__：函数名和限定名（含类名）
  ② __doc__：函数的 docstring
  ③ __defaults__ / __kwdefaults__：默认参数值
  ④ __annotations__：类型注解字典
  ⑤ __code__：字节码对象，内含 co_varnames / co_argcount 等
  ⑥ __closure__：闭包捕获的自由变量
  ⑦ __globals__ / __module__ / __dict__：函数的环境信息
"""

# 阶段模块：①②③④ 在 function_basics.py，⑤⑥⑦ 在 function_internals.py
import function_basics
import function_internals


if __name__ == "__main__":
    function_basics.main()
    function_internals.main()
