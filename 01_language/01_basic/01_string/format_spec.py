"""字符串格式化 —— 数字格式 / 对齐填充 / 日期

Python 3.12。
运行: python format_spec.py

演示：
  ③ 数字格式：宽度 / 精度 / 千分位 / 进制
  ④ 对齐与填充
  ⑤ 日期格式化
"""
from datetime import datetime


def demo03_number_format():
    """③ 数字格式化

    f"{value:格式说明符}"
    格式说明符：[填充][对齐][宽度][,][.精度][类型]

    类型：
      d   整数
      f   浮点数（固定小数位）
      e   科学计数法
      %   百分比
      b   二进制
      o   八进制
      x   十六进制
    """
    print("\n③ 数字格式")

    n = 1234567.891

    print(f"  默认:        {n}")
    print(f"  2位小数:     {n:.2f}")          # 1234567.89
    print(f"  千分位:      {n:,.2f}")         # 1,234,567.89
    print(f"  科学计数:    {n:.2e}")          # 1.23e+06
    print(f"  百分比:      {0.756:.1%}")      # 75.6%

    # 整数进制
    num = 255
    print(f"  十进制:  {num:d}")
    print(f"  二进制:  {num:b}")              # 11111111
    print(f"  八进制:  {num:o}")              # 377
    print(f"  十六进制:{num:x}")              # ff
    print(f"  十六进制:{num:X}")              # FF（大写）
    print(f"  带前缀:  {num:#x}")             # 0xff


def demo04_align():
    """④ 对齐与填充

    f"{value:[填充字符][对齐方式][宽度]}"
    对齐方式：
      <   左对齐（str 默认）
      >   右对齐（数字默认）
      ^   居中
      =   符号后填充（仅数字）
    """
    print("\n④ 对齐与填充")

    # 基础对齐
    for name, score in [("Alice", 99), ("Bob", 75), ("Charlie", 60)]:
        print(f"  {name:<10} {score:>5} 分")  # 姓名左对齐10位，分数右对齐5位

    print()

    # 填充字符
    print(f"  {'标题':^20}")          # 居中，空格填充
    print(f"  {'标题':=^20}")         # 居中，= 填充
    print(f"  {'标题':-^20}")         # 居中，- 填充

    print()

    # 数字填充
    for i in range(1, 6):
        print(f"  第 {i:02d} 条")     # 宽度2，0填充：01 02 03...


def demo05_datetime_format():
    """⑤ 日期时间格式化

    f-string 里可以直接用 strftime 格式符，或者先格式化再嵌入。
    """
    print("\n⑤ 日期格式")

    now = datetime.now()

    # 直接在 f-string 里用格式说明符
    print(f"  完整日期时间: {now:%Y-%m-%d %H:%M:%S}")
    print(f"  仅日期:       {now:%Y-%m-%d}")
    print(f"  仅时间:       {now:%H:%M}")
    print(f"  年/月/日:     {now:%Y}/{now:%m}/{now:%d}")
    print(f"  星期:         {now:%A}")    # 英文星期


def main():
    """按顺序运行本阶段全部 demo。"""
    demo03_number_format()
    demo04_align()
    demo05_datetime_format()


if __name__ == "__main__":
    main()
