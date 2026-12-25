"""字符串创建 —— 拼接、重复与 bytes 字面量

Python 3.12。
运行: python create_concat_bytes.py

演示：
  ④ 字符串拼接与重复
  ⑤ bytes 字面量
"""


def demo04_concat():
    """④ 字符串拼接与重复

    + 拼接：清晰但低效（每次创建新字符串）
    * 重复：重复字符串 N 次
    join：拼接多个字符串的高效方式（推荐）
    """
    print("\n④ 拼接与重复")

    # + 拼接
    s = "hello" + ", " + "world"
    print("  + 拼接:", s)

    # 字面量相邻自动拼接（编译期合并，不创建中间对象）
    s2 = ("hello"
          ", "
          "world")
    print("  字面量相邻:", s2)

    # * 重复
    print("  * 重复:", "ha" * 3)     # 'hahaha'
    print("  分隔线:", "-" * 20)

    # join：拼接列表元素，效率最高
    words = ["python", "is", "great"]
    print("  join:", " ".join(words))
    print("  join 逗号:", ",".join(words))


def demo05_bytes():
    """⑤ bytes 字面量

    bytes 是字节序列，存储二进制数据（网络、文件、加密）。
    字面量写法：b"..." 或 b'...'，只能包含 ASCII 字符（0-127）。

    与 str 的区别：
      str   → 文本，Unicode 字符，人类可读
      bytes → 字节，二进制数据，需要指定编码才能转为 str
    """
    print("\n⑤ bytes")

    b = b"hello"
    print("  bytes 字面量:", b)
    print("  类型:", type(b))
    print("  长度（字节数）:", len(b))     # 5
    print("  第一个字节:", b[0])           # 104（'h' 的 ASCII 码）

    # bytes 只接受 0-127 的字节值
    b2 = b"\x00\xff\x7f"
    print("  十六进制字节:", b2)

    # str → bytes（编码）
    s = "你好"
    b3 = s.encode("utf-8")
    print("  '你好' 编码为 utf-8:", b3)   # b'\xe4\xbd\xa0\xe5\xa5\xbd'
    print("  字节数:", len(b3))            # 6（每个汉字3字节）

    # bytes → str（解码）
    s2 = b3.decode("utf-8")
    print("  解码回 str:", s2)


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_concat()
    demo05_bytes()


if __name__ == "__main__":
    main()
