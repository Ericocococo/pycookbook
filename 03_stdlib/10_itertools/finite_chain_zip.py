"""itertools 有限迭代器基础 —— chain / takewhile / dropwhile / zip_longest

Python 3.12。
运行: python finite_chain_zip.py（也可由 02_finite.py 顺序调用）

有限迭代器：以输入数据为界，总会终止。

演示：
  ① chain：串联多个迭代器
  ② chain.from_iterable：从可迭代对象的可迭代对象串联
  ③ takewhile / dropwhile：按谓词截取/跳过前缀
  ④ zip_longest：以最长者为准
"""

import itertools


# ---------------------------------------------------------------------------
# ① chain
# ---------------------------------------------------------------------------

def demo01_chain():
    """① chain(*iterables)：依次串联，零拷贝"""
    print("① chain")

    a, b, c = [1, 2], [3, 4], [5]
    print(f"  chain([1,2],[3,4],[5]): {list(itertools.chain(a, b, c))}")

    # 扁平化一层嵌套
    nested = [[1, 2], [3, 4], [5]]
    flat = list(itertools.chain(*nested))
    print(f"  chain(*nested):         {flat}")

    # 拼接不同类型的迭代器
    mixed = list(itertools.chain("ABC", range(3), (10, 20)))
    print(f"  chain str+range+tuple:  {mixed}")


# ---------------------------------------------------------------------------
# ② chain.from_iterable
# ---------------------------------------------------------------------------

def demo02_chain_from_iterable():
    """② chain.from_iterable：惰性展开可迭代的可迭代对象"""
    print("\n② chain.from_iterable")

    # 等价于 chain(*iterables)，但惰性：不会先把外层展开成 list
    nested = [[1, 2], [3, 4], [5, 6]]
    flat = list(itertools.chain.from_iterable(nested))
    print(f"  from_iterable: {flat}")

    # 实际场景：把字典列表的 values 全部展开
    records = [{"tags": ["python", "iter"]}, {"tags": ["functools"]}, {"tags": []}]
    all_tags = list(itertools.chain.from_iterable(r["tags"] for r in records))
    print(f"  所有 tags: {all_tags}")


# ---------------------------------------------------------------------------
# ③ takewhile / dropwhile
# ---------------------------------------------------------------------------

def demo03_take_drop():
    """③ takewhile / dropwhile：按谓词处理前缀"""
    print("\n③ takewhile / dropwhile")

    data = [2, 4, 6, 7, 8, 10, 12]

    # takewhile：满足条件就取，首次不满足立刻停（后面的不再检查）
    taken = list(itertools.takewhile(lambda x: x % 2 == 0, data))
    print(f"  takewhile(偶数): {taken}")   # [2, 4, 6]（遇到 7 停）

    # dropwhile：满足条件就跳过，首次不满足后全部保留
    dropped = list(itertools.dropwhile(lambda x: x % 2 == 0, data))
    print(f"  dropwhile(偶数): {dropped}")  # [7, 8, 10, 12]

    # 实际场景：解析有头部注释的配置文件
    lines = [
        "# 注释1",
        "# 注释2",
        "",
        "key = value",
        "# 内联注释（不跳过）",
        "other = data",
    ]
    content = list(itertools.dropwhile(lambda l: l.startswith("#"), lines))
    print(f"  跳过头部注释: {content}")


# ---------------------------------------------------------------------------
# ④ zip_longest
# ---------------------------------------------------------------------------

def demo04_zip_longest():
    """④ zip_longest：以最长者为准，短的补 fillvalue"""
    print("\n④ zip_longest")

    names = ["Alice", "Bob", "Carol"]
    scores = [95, 87]                    # 少一个

    # 内置 zip 按最短截断
    zipped = list(zip(names, scores))
    print(f"  zip（截断）:           {zipped}")

    # zip_longest 补 None
    zipped_long = list(itertools.zip_longest(names, scores))
    print(f"  zip_longest(默认 None): {zipped_long}")

    # 自定义 fillvalue
    zipped_fill = list(itertools.zip_longest(names, scores, fillvalue=0))
    print(f"  zip_longest(fill=0):    {zipped_fill}")

    # 多个序列
    a = [1, 2, 3, 4]
    b = ["a", "b"]
    c = [True]
    print(f"  三列 zip_longest: {list(itertools.zip_longest(a, b, c, fillvalue='-'))}")


def main():
    """顺序运行本阶段全部 demo"""
    demo01_chain()
    demo02_chain_from_iterable()
    demo03_take_drop()
    demo04_zip_longest()


if __name__ == "__main__":
    main()
