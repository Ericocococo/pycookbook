"""对象标识与哈希 —— id / is vs == / hash

Python 3.12。
运行: python id_hash_basics.py

演示：
  ① id()：对象的唯一标识（内存地址）
  ② is vs ==：身份比较 vs 值比较
  ③ hash()：哈希值，决定对象能否放进 set/dict
"""


def demo01_id():
    """① id()：对象唯一标识

    id(obj) 返回对象的唯一整数标识，在 CPython 里就是内存地址。
    同一个对象在其生命周期内 id 不变。
    不同对象的 id 可能相同（对象销毁后，新对象可以复用地址）。
    """
    print("① id()")

    a = [1, 2, 3]
    b = a           # b 和 a 指向同一个对象
    c = [1, 2, 3]   # c 是新对象，内容相同但不是同一个

    print(f"  a id={id(a)}")
    print(f"  b id={id(b)}  (b = a，同一个对象)")
    print(f"  c id={id(c)}  (c 是新列表，不同对象)")
    print(f"  id(a) == id(b): {id(a) == id(b)}")   # True
    print(f"  id(a) == id(c): {id(a) == id(c)}")   # False

    # 修改 a，b 也会变（因为是同一个对象）
    a.append(4)
    print(f"  修改 a 后，b = {b}")   # [1, 2, 3, 4]


def demo02_is_vs_equal():
    """② is vs ==：最容易混淆的区别

    ==   值相等（调用 __eq__）：内容是否相同
    is   身份相同（比较 id）：是否是同一个对象

    规则：
      is None / is not None  → 始终用 is，因为 None 是单例
      比较值是否相等         → 始终用 ==
      永远不要用 is 比较字符串、整数、列表等（结果不稳定）
    """
    print("\n② is vs ==")

    a = [1, 2, 3]
    b = [1, 2, 3]   # 内容相同，但不同对象

    print(f"  a == b: {a == b}")    # True（值相等）
    print(f"  a is b: {a is b}")    # False（不是同一个对象）

    # None 比较必须用 is
    x = None
    print(f"\n  None 比较:")
    print(f"  x is None:  {x is None}")   # 正确写法
    print(f"  x == None:  {x == None}")   # 能用但不推荐

    # is 的正确使用场景：单例（None / True / False）
    print(f"\n  True/False 是单例:")
    print(f"  True is True:   {True is True}")
    print(f"  False is False: {False is False}")


def demo03_hash():
    """③ hash()：哈希值

    hash(obj) 返回对象的整数哈希值。
    哈希值决定对象在 dict / set 中的存储位置。

    可哈希的对象：数字、字符串、元组（含不可哈希元素的除外）、frozenset
    不可哈希的对象：list、dict、set（可变对象）

    规则：
      相等的对象必须有相同的哈希值（a == b → hash(a) == hash(b)）
      反之不成立（哈希碰撞是正常的）
    """
    print("\n③ hash()")

    # 可哈希类型
    hashables = [42, 3.14, "hello", (1, 2, 3), True, None]
    for v in hashables:
        print(f"  hash({v!r:15}) = {hash(v)}")

    # 不可哈希类型
    print()
    for v in [[1, 2], {"a": 1}, {1, 2}]:
        try:
            hash(v)
        except TypeError as e:
            print(f"  hash({v!r}) → {e}")

    # 相等的值哈希相同
    print(f"\n  hash(1) == hash(1.0) == hash(True): "
          f"{hash(1) == hash(1.0) == hash(True)}")  # True！
    print(f"  1 == 1.0 == True: {1 == 1.0 == True}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_id()
    demo02_is_vs_equal()
    demo03_hash()


if __name__ == "__main__":
    main()
