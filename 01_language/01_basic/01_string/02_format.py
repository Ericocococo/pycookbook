"""字符串 —— 格式化

Python 3.12。
运行: python 02_format.py

演示：
  ① f-string 基础（Python 3.6+，推荐）
  ② f-string 表达式与调用
  ③ 数字格式：宽度 / 精度 / 千分位 / 进制
  ④ 对齐与填充
  ⑤ 日期格式化
  ⑥ str.format()（旧写法，兼容 3.6 以前）
  ⑦ % 格式化（更旧，了解即可）

学习阶段：
  ①–② f-string 基础与表达式 → format_fstring.py
  ③–⑤ 数字格式 / 对齐 / 日期 → format_spec.py
  ⑥–⑦ str.format() 与 % → format_legacy.py
"""
import format_fstring
import format_spec
import format_legacy


if __name__ == "__main__":
    format_fstring.main()
    format_spec.main()
    format_legacy.main()
