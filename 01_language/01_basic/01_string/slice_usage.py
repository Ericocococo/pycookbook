"""字符串切片 —— 常用技巧与不可变特性

Python 3.12。
运行: python slice_usage.py

演示：
  ④ 常用切片技巧：反转 / 隔位 / 去头去尾
  ⑤ 字符串不可变：切片返回新字符串
"""


def demo04_tricks():
    """④ 常用切片技巧

    这些是实际代码里高频出现的切片用法。
    """
    print("\n④ 常用技巧")

    s = "hello world"

    # 反转字符串
    print("  反转:", s[::-1])                     # 'dlrow olleh'

    # 取前N个字符
    print("  前5个:", s[:5])                      # 'hello'

    # 取后N个字符
    print("  后5个:", s[-5:])                     # 'world'

    # 去掉前N个字符
    print("  去掉前6个:", s[6:])                  # 'world'

    # 去掉后N个字符
    print("  去掉后6个:", s[:-6])                 # 'hello'

    # 取中间部分（去头去尾）
    bracketed = "[hello world]"
    print("  去掉首尾[]:", bracketed[1:-1])       # 'hello world'

    # 判断回文
    word = "racecar"
    print(f"  '{word}' 是回文:", word == word[::-1])

    # 每隔一个字符取样
    data = "a1b2c3d4e5"
    letters = data[::2]
    digits = data[1::2]
    print("  字母:", letters)    # 'abcde'
    print("  数字:", digits)     # '12345'


def demo05_immutable():
    """⑤ 字符串不可变

    不能通过索引或切片赋值，所有"修改"都是创建新字符串。
    如果需要频繁修改字符，用 list 再 join 效率更高。
    """
    print("\n⑤ 不可变特性")

    s = "hello"

    # 不能赋值
    try:
        s[0] = "H"
    except TypeError as e:
        print("  不能赋值:", e)

    # 正确做法：创建新字符串
    s2 = "H" + s[1:]
    print("  修改首字母:", s2)    # 'Hello'

    # 频繁修改时：list → join
    chars = list("hello")
    chars[0] = "H"
    chars[-1] = "O"
    result = "".join(chars)
    print("  list 修改后 join:", result)    # 'HellO'

    # id 验证：每次"修改"都是新对象
    a = "hello"
    b = a.upper()
    print(f"  a id={id(a)}, b id={id(b)}, 是同一个对象: {a is b}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_tricks()
    demo05_immutable()


if __name__ == "__main__":
    main()
