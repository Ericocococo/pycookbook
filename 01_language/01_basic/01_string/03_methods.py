"""字符串 —— 常用方法

Python 3.12。
运行: python 03_methods.py

str 的方法全部返回新字符串，原字符串不变（字符串不可变）。

演示：
  ① 查找：find / index / count / in
  ② 替换：replace / translate
  ③ 分割与合并：split / rsplit / splitlines / join
  ④ 大小写：upper / lower / title / capitalize / swapcase
  ⑤ 去空白：strip / lstrip / rstrip
  ⑥ 判断：startswith / endswith / isdigit / isalpha / isspace
  ⑦ 填充：center / ljust / rjust / zfill

学习阶段：
  ①–③ 查找 / 替换 / 分割合并 → methods_lookup.py
  ④–⑥ 大小写 / 去空白 / 判断 → methods_transform.py
  ⑦–⑧ 填充对齐 / partition → methods_padding.py
"""
import methods_lookup
import methods_transform
import methods_padding


if __name__ == "__main__":
    methods_lookup.main()
    methods_transform.main()
    methods_padding.main()
