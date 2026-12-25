"""字符串方法 —— 填充对齐 / partition 切三段

Python 3.12。
运行: python methods_padding.py

演示：
  ⑦ 填充：center / ljust / rjust / zfill
  ⑧ partition / rpartition：切三段
"""


def demo07_pad():
    """⑦ 填充对齐

    center(width, fillchar)  居中，默认空格填充
    ljust(width, fillchar)   左对齐（右边填充）
    rjust(width, fillchar)   右对齐（左边填充）
    zfill(width)             左边填 0（常用于序号、编号）
    """
    print("\n⑦ 填充对齐")

    s = "hello"
    print("  center(20):", s.center(20))
    print("  center(20,'*'):", s.center(20, "*"))
    print("  ljust(20,'-'):", s.ljust(20, "-"))
    print("  rjust(20,'-'):", s.rjust(20, "-"))

    # zfill：序号补零
    for i in [1, 10, 100]:
        print(f"  {str(i).zfill(4)}")    # 0001, 0010, 0100


def demo08_partition():
    """⑧ partition / rpartition：切三段

    partition(sep)   从左找第一个 sep，返回 (前, sep, 后) 三元组
    rpartition(sep)  从右找最后一个 sep，返回 (前, sep, 后) 三元组

    与 split 的区别：
      - 固定返回三元组，长度可预期，方便解包
      - 保留分隔符本身
      - 找不到时不报错：返回 (原串, '', '')，可用 sep 是否为空来判断

    适合场景：解析 key=value / host:port / 路径分割等固定格式
    """
    print("\n⑧ partition / rpartition")

    s = "hello:world:python"

    # partition：从左找第一个
    print("  partition(':'):", s.partition(":"))    # ('hello', ':', 'world:python')

    # rpartition：从右找最后一个
    print("  rpartition(':'):", s.rpartition(":"))  # ('hello:world', ':', 'python')

    # 找不到分隔符
    print("  找不到:", "hello".partition(":"))       # ('hello', '', '')

    # 用 sep 是否为空来判断是否找到
    for line in ["host=localhost", "no-equal-sign"]:
        before, sep, after = line.partition("=")
        if sep:
            print(f"  解析成功 → key={before!r}, value={after!r}")
        else:
            print(f"  不含 '=' → {before!r}")

    # 实际场景：解析 URL 里的协议
    url = "https://www.example.com/page"
    scheme, _, rest = url.partition("://")
    print(f"  协议={scheme!r}, 地址={rest!r}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo07_pad()
    demo08_partition()


if __name__ == "__main__":
    main()
