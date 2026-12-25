"""字符串编码 —— encode/decode 基础、常见编码与错误处理

Python 3.12。
运行: python encode_basics.py

演示：
  ① encode / decode 基础
  ② 常见编码：utf-8 / gbk / ascii
  ③ 编码错误处理：errors 参数
"""


def demo01_basic():
    """① encode / decode 基础

    str.encode(encoding)    str → bytes
    bytes.decode(encoding)  bytes → str

    不指定编码时，默认 utf-8。
    """
    print("① encode / decode 基础")

    s = "hello, 世界"

    # str → bytes
    b_utf8 = s.encode("utf-8")
    print("  原始 str:", s)
    print("  utf-8 编码:", b_utf8)
    print("  字节数:", len(b_utf8))       # 13（hello,=7，每个汉字3字节）
    print("  字符数:", len(s))            # 9

    # bytes → str
    s2 = b_utf8.decode("utf-8")
    print("  解码回 str:", s2)
    print("  还原成功:", s == s2)

    # 默认编码是 utf-8
    b_default = s.encode()              # 等价于 s.encode("utf-8")
    print("  默认编码:", b_default == b_utf8)


def demo02_encodings():
    """② 常见编码对比

    utf-8   国际通用，变长（ASCII 1字节，汉字 3字节），推荐
    gbk     Windows 中文系统默认，汉字 2字节，兼容 GB2312
    ascii   只能编码英文和标点（0-127），编码汉字会报错
    latin-1 西欧语言，单字节，0-255 全部有效（不会报错）
    """
    print("\n② 常见编码对比")

    s = "hello 中文"

    for enc in ["utf-8", "gbk"]:
        b = s.encode(enc)
        print(f"  {enc:8s}: {b}  ({len(b)} 字节)")

    # ascii 不能编码中文
    try:
        s.encode("ascii")
    except UnicodeEncodeError as e:
        print(f"  ascii:   编码失败 → {e}")

    # 各编码的汉字字节数
    char = "中"
    print(f"\n  '中' 字在各编码中的字节数:")
    for enc in ["utf-8", "gbk", "utf-16"]:
        b = char.encode(enc)
        print(f"    {enc:8s}: {len(b)} 字节  {b.hex()}")


def demo03_errors():
    """③ 编码错误处理：errors 参数

    encode 和 decode 都支持 errors 参数：
      'strict'  （默认）遇到无法处理的字符抛 UnicodeError
      'ignore'  忽略无法处理的字符
      'replace' 用 ? 或 \\ufffd 替换
      'xmlcharrefreplace'  encode 时替换为 XML 字符引用（&amp;#xxx;）
      'backslashreplace'   encode 时替换为 \\uXXXX 形式
    """
    print("\n③ errors 参数")

    s = "hello 中文 world"

    # encode 时处理不支持的字符
    for err in ["ignore", "replace", "xmlcharrefreplace", "backslashreplace"]:
        b = s.encode("ascii", errors=err)
        print(f"  encode ascii errors={err!r:20s}: {b}")

    print()

    # decode 时处理坏字节
    bad_bytes = b"hello \xff\xfe world"   # 包含无效 utf-8 字节
    for err in ["ignore", "replace"]:
        s2 = bad_bytes.decode("utf-8", errors=err)
        print(f"  decode utf-8 errors={err!r:10s}: {s2!r}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_basic()
    demo02_encodings()
    demo03_errors()


if __name__ == "__main__":
    main()
