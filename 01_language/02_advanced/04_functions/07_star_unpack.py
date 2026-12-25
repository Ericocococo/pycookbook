"""* 与 ** —— 收集与解包

Python 3.12。
运行: python 07_star_unpack.py

* 和 ** 在不同位置有不同含义：
  - 函数定义中：收集多余的位置参数 / 关键字参数
  - 函数调用中：把序列/字典展开为独立参数
  - 赋值语句中：捕获剩余元素
  - 字面量中：  合并序列或字典

演示：
  ① 函数定义：*args / **kwargs 收集参数
  ② 函数调用：* / ** 解包参数
  ③ 赋值解包：*rest 捕获剩余元素
  ④ 字面量合并：[*a, *b] / {**d1, **d2}
  ⑤ 仅限关键字参数（* 作分隔符）
  ⑥ 仅限位置参数（/ 作分隔符，Python 3.8+）

阶段模块：
  star_unpack_basics.py   → ①②③
  star_unpack_advanced.py → ④⑤⑥
"""

import star_unpack_basics
import star_unpack_advanced


if __name__ == "__main__":
    star_unpack_basics.main()
    star_unpack_advanced.main()
