"""字符串 —— 创建方式

Python 3.12。
运行: python 01_create.py

演示：
  ① 单引号 / 双引号 / 三引号
  ② 转义字符
  ③ raw 字符串（r"..."）：不处理转义
  ④ 字符串拼接与重复
  ⑤ bytes 字面量

学习阶段：
  ①–③ 字面量语法 → create_literals.py
  ④–⑤ 拼接与 bytes → create_concat_bytes.py
"""
import create_literals
import create_concat_bytes


if __name__ == "__main__":
    create_literals.main()
    create_concat_bytes.main()
