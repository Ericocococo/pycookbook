"""字符串格式化 —— str.format() 与 % 格式化（旧写法）

Python 3.12。
运行: python format_legacy.py

演示：
  ⑥ str.format()（旧写法，兼容 3.6 以前）
  ⑦ % 格式化（更旧，了解即可）
"""


def demo06_format_method():
    """⑥ str.format()

    Python 3.6 以前的主流写法，现在遇到旧代码时能看懂即可。
    花括号 {} 是占位符，按位置或名称替换。
    """
    print("\n⑥ str.format()")

    # 按位置
    print("  {}年{}月{}日".format(2026, 7, 6))

    # 指定索引
    print("  {0} 和 {1}，再说一遍 {0}".format("苹果", "香蕉"))

    # 按名称
    print("  {name} 今年 {age} 岁".format(name="Alice", age=30))

    # 格式说明符同样适用
    print("  {:.2f}".format(3.14159))
    print("  {:>10}".format("right"))


def demo07_percent_format():
    """⑦ % 格式化（最老，了解即可）

    Python 2 时代遗留，现在基本只在 logging 模块里还会见到。
    """
    print("\n⑦ % 格式化（旧）")

    name = "Alice"
    score = 99.5

    print("  %s 得了 %.1f 分" % (name, score))
    print("  整数: %d，十六进制: %x" % (255, 255))

    # logging 模块仍用这种格式（延迟求值，不格式化就不消耗）
    import logging
    logging.basicConfig(level=logging.DEBUG)
    logging.debug("用户 %s 登录", name)   # 日志里仍推荐 % 格式


def main():
    """按顺序运行本阶段全部 demo。"""
    demo06_format_method()
    demo07_percent_format()


if __name__ == "__main__":
    main()
