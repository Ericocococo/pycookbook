"""字符串方法 —— 大小写 / 去空白 / 判断

Python 3.12。
运行: python methods_transform.py

演示：
  ④ 大小写：upper / lower / title / capitalize / swapcase
  ⑤ 去空白：strip / lstrip / rstrip
  ⑥ 判断：startswith / endswith / isdigit / isalpha / isspace
"""


def demo04_case():
    """④ 大小写转换

    upper()       全大写
    lower()       全小写
    title()       每个单词首字母大写
    capitalize()  只有整个字符串的第一个字母大写
    swapcase()    大小写互换
    casefold()    激进小写（处理德语ß等特殊字符，用于大小写不敏感比较）
    """
    print("\n④ 大小写")

    s = "hello World PYTHON"

    print("  upper():", s.upper())
    print("  lower():", s.lower())
    print("  title():", s.title())           # Hello World Python
    print("  capitalize():", s.capitalize()) # Hello world python
    print("  swapcase():", s.swapcase())     # HELLO wORLD python

    # casefold 用于大小写不敏感比较（比 lower 更彻底）
    print("  'ß'.lower():", "ß".lower())         # ß（德语字符）
    print("  'ß'.casefold():", "ß".casefold())   # ss（展开为 ss）


def demo05_strip():
    """⑤ 去空白（及指定字符）

    strip()    去除两端空白（空格、\\n、\\t、\\r）
    lstrip()   只去左端
    rstrip()   只去右端

    也可以传入字符集，去除两端出现在集合中的字符（不是子串！）
    """
    print("\n⑤ 去空白")

    s = "  \t hello world \n  "
    print("  原始:", repr(s))
    print("  strip():", repr(s.strip()))
    print("  lstrip():", repr(s.lstrip()))
    print("  rstrip():", repr(s.rstrip()))

    # 去除指定字符集（常见误解：是字符集，不是子串）
    s2 = "###hello###world###"
    print("  strip('#'):", s2.strip("#"))    # 'hello###world'（只去两端的#）

    s3 = "xyz_hello_xyz"
    print("  strip('xyz'):", s3.strip("xyz"))   # '_hello_'（去掉两端的x/y/z字符）


def demo06_check():
    """⑥ 判断方法（返回 bool）

    startswith(prefix)   是否以 prefix 开头（支持元组）
    endswith(suffix)     是否以 suffix 结尾（支持元组）
    isdigit()            是否全是数字字符
    isalpha()            是否全是字母
    isalnum()            是否全是字母或数字
    isspace()            是否全是空白字符
    isupper() / islower() 是否全大/小写
    """
    print("\n⑥ 判断")

    # startswith / endswith
    url = "https://www.example.com/page.html"
    print("  startswith('https'):", url.startswith("https"))
    print("  endswith('.html'):", url.endswith(".html"))

    # 支持元组：匹配任意一个即为 True
    filename = "photo.jpg"
    print("  是图片:", filename.endswith((".jpg", ".png", ".gif")))

    # 字符判断
    tests = ["123", "abc", "abc123", "   ", "Hello", "HELLO", "123abc!"]
    print(f"\n  {'字符串':12s} {'isdigit':8s} {'isalpha':8s} {'isalnum':8s} {'isspace':8s}")
    for t in tests:
        print(f"  {t!r:12s} {str(t.isdigit()):8s} {str(t.isalpha()):8s} "
              f"{str(t.isalnum()):8s} {str(t.isspace()):8s}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_case()
    demo05_strip()
    demo06_check()


if __name__ == "__main__":
    main()
