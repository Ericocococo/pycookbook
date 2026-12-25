"""对象表示 —— print 参数：sep / end / file

Python 3.12。
运行: python print_params.py

演示：
  ① sep：多个参数之间的分隔符
  ② end：结尾字符（默认换行）
  ③ file：输出到文件或 stderr
"""
import sys


def demo01_sep():
    """① sep：控制多个参数之间的分隔符，默认空格

    print 可以接受多个参数，sep 指定它们之间的分隔符。
    """
    print("① sep 参数")

    # 默认 sep=' '
    print("  默认:", "a", "b", "c")            # a b c

    # 自定义分隔符
    print("  逗号:", "a", "b", "c", sep=",")   # a,b,c
    print("  竖线:", "a", "b", "c", sep="|")   # a|b|c
    print("  无分隔:", "a", "b", "c", sep="")  # abc
    print("  换行:", "a", "b", "c", sep="\n")  # 每个占一行

    # 打印日期：等价于 f"{y}-{m}-{d}"
    y, m, d = 2026, 7, 6
    print("  日期:", y, m, d, sep="-")         # 2026-7-6

    # 打印路径
    parts = ["home", "user", "documents"]
    print("  路径:", *parts, sep="/")           # home/user/documents


def demo02_end():
    """② end：结尾字符，默认 '\\n'（换行）

    设置 end='' 可以在同一行追加内容，
    常用于进度显示或拼接输出。
    """
    print("\n② end 参数")

    # 默认 end='\n'，每次 print 自动换行
    print("  第一行")
    print("  第二行")

    # end='' 不换行，下一个 print 接着写
    print("  不换行: ", end="")
    print("接着这里", end="")
    print("再接着")

    # end 可以是任意字符串
    items = ["苹果", "香蕉", "橙子"]
    for item in items:
        print(f"  {item}", end=" | ")
    print()    # 最后补一个换行


def demo03_file():
    """③ file：输出目标，默认 sys.stdout

    可以把 print 的输出重定向到：
      - sys.stderr：打印错误信息
      - 文件对象：写入文件
      - StringIO：写入内存字符串
    """
    print("\n③ file 参数")

    # 打印到 stderr（错误/日志信息）
    print("  这是错误信息", file=sys.stderr)
    print("  这是正常输出")   # 两行顺序可能不同，stderr 和 stdout 独立缓冲

    # 打印到文件
    import tempfile, os
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt",
                                     delete=False, encoding="utf-8") as f:
        print("第一行", file=f)
        print("第二行", file=f)
        print(42, 3.14, file=f)
        tmp = f.name

    with open(tmp, encoding="utf-8") as f:
        print("  文件内容:")
        for line in f:
            print("   ", repr(line), end="")
    os.unlink(tmp)

    # 打印到 StringIO（捕获 print 输出为字符串）
    from io import StringIO
    buf = StringIO()
    print("hello", "world", sep="-", file=buf)
    print(42, file=buf)
    result = buf.getvalue()
    print(f"\n  StringIO 捕获: {result!r}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_sep()
    demo02_end()
    demo03_file()


if __name__ == "__main__":
    main()
