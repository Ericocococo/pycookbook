"""对象表示 —— f-string 转换符与 repr 调试价值

Python 3.12。
运行: python repr_debug.py

演示：
  ④ f-string 里的 !s / !r / !a 转换符
  ⑤ repr 在调试中的价值
"""


def demo04_fstring_conversion():
    """④ f-string 里的转换符 !s / !r / !a

    f"{value!s}"  → 等价于 f"{str(value)}"
    f"{value!r}"  → 等价于 f"{repr(value)}"
    f"{value!a}"  → 等价于 f"{ascii(value)}"

    最常用：!r，调试时显示带引号的字符串，一眼看出内容。
    """
    print("\n④ f-string 转换符")

    s = "hello\nworld"
    name = "你好"

    print(f"  默认  f'{{s}}':  {s}")          # 换行生效
    print(f"  !s    f'{{s!s}}': {s!s}")        # 同默认
    print(f"  !r    f'{{s!r}}': {s!r}")        # 'hello\\nworld'，调试利器
    print(f"  !a    f'{{name!a}}': {name!a}")  # '\\u4f60\\u597d'


def demo05_repr_debug():
    """⑤ repr 在调试中的价值

    repr 能暴露肉眼看不到的差异：
      - 字符串两端的空格
      - 换行符 vs 空格
      - Unicode 字符
      - None vs 空字符串
    """
    print("\n⑤ repr 调试价值")

    # 场景：两个看起来一样的字符串，比较却不相等
    a = "hello "     # 末尾有空格
    b = "hello"

    print(f"  a == b: {a == b}")          # False
    print(f"  str: '{a}' == '{b}'")       # 肉眼看不出差异
    print(f"  repr: {repr(a)} == {repr(b)}")   # 立刻看出空格

    # 场景：None vs 空字符串
    values = [None, "", "0", 0, False]
    print("\n  容易混淆的值（用 repr 区分）:")
    for v in values:
        print(f"    repr: {repr(v):10s}  bool: {bool(v)}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_fstring_conversion()
    demo05_repr_debug()


if __name__ == "__main__":
    main()
