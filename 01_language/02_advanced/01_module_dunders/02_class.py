"""dunder 属性 —— 类级：__init__ / __repr__ / __eq__ / __slots__ / 运算符重载

Python 3.12。运行: python 02_class.py

类的特殊方法分五类：
  ① 生命周期：__init__ / __new__ / __del__
  ② 字符串：  __repr__ / __str__
  ③ 比较/哈希：__eq__ / __lt__ / __hash__ / __bool__
  ④ 容器模拟：__getitem__ / __setitem__ / __iter__ / __contains__
  ⑤ 其他：    __call__ / __enter__ / __slots__ / __class__
"""

# 阶段模块：①② 在 class_basics.py，③④ 在 class_protocols.py，⑤ 在 class_advanced.py
import class_basics
import class_protocols
import class_advanced


if __name__ == "__main__":
    class_basics.main()
    class_protocols.main()
    class_advanced.main()
