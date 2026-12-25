"""对象标识与哈希 —— 自定义 __hash__/__eq__ 与驻留陷阱

Python 3.12。
运行: python id_hash_custom_intern.py

演示：
  ④ __hash__ / __eq__：自定义哈希和相等
  ⑤ 小整数缓存和字符串驻留：is 的陷阱
"""


def demo04_custom_hash():
    """④ 自定义 __hash__ 和 __eq__

    定义了 __eq__ 的类，__hash__ 会被自动设为 None（不可哈希）。
    如果想让对象可以放进 set/dict，必须同时定义 __hash__。

    规则：__eq__ 相等的两个对象，__hash__ 必须返回相同值。
    """
    print("\n④ 自定义 __hash__ / __eq__")

    class Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y

        def __eq__(self, other):
            if not isinstance(other, Point):
                return NotImplemented
            return self.x == other.x and self.y == other.y

        def __hash__(self):
            # 用 tuple 的哈希（相等的 Point 哈希相同）
            return hash((self.x, self.y))

        def __repr__(self):
            return f"Point({self.x}, {self.y})"

    p1 = Point(1, 2)
    p2 = Point(1, 2)   # 内容相同
    p3 = Point(3, 4)

    print(f"  p1 == p2: {p1 == p2}")          # True
    print(f"  p1 is p2: {p1 is p2}")          # False（不同对象）
    print(f"  hash(p1) == hash(p2): {hash(p1) == hash(p2)}")  # True

    # 可以放进 set 和 dict 了
    s = {p1, p2, p3}
    print(f"  set{{{p1}, {p2}, {p3}}} = {s}")   # p1 和 p2 是同一个元素，只保留一个

    d = {p1: "point1"}
    print(f"  用 p2 查 dict（p1 == p2）: {d[p2]}")   # 能找到，因为相等


def demo05_intern():
    """⑤ 小整数缓存与字符串驻留（is 的陷阱）

    CPython 优化：
      小整数（-5 到 256）会被缓存，同一个值总是同一个对象
      简单字符串字面量会被"驻留"（intern），可能是同一个对象

    这导致 is 比较整数/字符串时结果不稳定，严重依赖实现细节。
    这是永远不应该用 is 比较值的根本原因。
    """
    print("\n⑤ 小整数缓存与字符串驻留（陷阱）")

    # 小整数缓存：-5 到 256 是同一个对象
    a = 100
    b = 100
    print(f"  a = b = 100: a is b = {a is b}")   # True（缓存）

    c = 1000
    d = 1000
    print(f"  c = d = 1000: c is d = {c is d}")  # False（超出缓存范围）

    # 字符串驻留
    s1 = "hello"
    s2 = "hello"
    print(f"\n  s1 = s2 = 'hello': s1 is s2 = {s1 is s2}")   # True（驻留）

    s3 = "hello world"
    s4 = "hello world"
    print(f"  含空格的字符串: s3 is s4 = {s3 is s4}")         # 可能 True 也可能 False

    # 结论
    print("\n  结论：不要用 is 比较整数/字符串，用 ==")
    print(f"  100 == 100: {100 == 100}")     # 永远可靠
    print(f"  'hello' == 'hello': {'hello' == 'hello'}")  # 永远可靠


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_custom_hash()
    demo05_intern()


if __name__ == "__main__":
    main()
