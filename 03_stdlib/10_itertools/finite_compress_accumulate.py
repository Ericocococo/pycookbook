"""itertools 有限迭代器进阶 —— compress / starmap / accumulate

Python 3.12。
运行: python finite_compress_accumulate.py（也可由 02_finite.py 顺序调用）

演示：
  ⑤ compress：按掩码过滤
  ⑥ starmap：解包参数的 map
  ⑦ accumulate：累积中间值
"""

import itertools
import operator


# ---------------------------------------------------------------------------
# ⑤ compress
# ---------------------------------------------------------------------------

def demo05_compress():
    """⑤ compress(data, selectors)：按掩码过滤"""
    print("\n⑤ compress")

    data = ["A", "B", "C", "D", "E"]
    mask = [1, 0, 1, 0, 1]

    selected = list(itertools.compress(data, mask))
    print(f"  compress 按掩码: {selected}")

    # 实际场景：根据权限过滤菜单
    menu = ["首页", "用户管理", "商品", "报表", "系统设置"]
    perms = [True, False, True, True, False]
    visible = list(itertools.compress(menu, perms))
    print(f"  可见菜单: {visible}")


# ---------------------------------------------------------------------------
# ⑥ starmap
# ---------------------------------------------------------------------------

def demo06_starmap():
    """⑥ starmap(func, iterable)：自动解包每个元素作为参数"""
    print("\n⑥ starmap")

    # map 版本（需要手动传两个序列）
    pairs = [(2, 3), (4, 2), (10, 3)]

    # starmap 自动解包 (2, 3) → pow(2, 3)
    results = list(itertools.starmap(pow, pairs))
    print(f"  starmap(pow, pairs):  {results}")

    # 等价于 map(lambda p: pow(*p), pairs)
    results2 = list(map(lambda p: pow(*p), pairs))
    print(f"  map(lambda p: pow(*p)): {results2}")

    # 字符串格式化
    data = [("Alice", 30), ("Bob", 25), ("Carol", 35)]
    formatted = list(itertools.starmap(lambda n, a: f"{n}({a}岁)", data))
    print(f"  starmap 格式化: {formatted}")


# ---------------------------------------------------------------------------
# ⑦ accumulate
# ---------------------------------------------------------------------------

def demo07_accumulate():
    """⑦ accumulate：累积中间值序列（vs reduce 只返回最终值）"""
    print("\n⑦ accumulate")

    nums = [1, 2, 3, 4, 5]

    # 默认：累加（前缀和）
    prefix_sum = list(itertools.accumulate(nums))
    print(f"  前缀和:        {prefix_sum}")

    # 自定义：前缀积
    prefix_prod = list(itertools.accumulate(nums, operator.mul))
    print(f"  前缀积:        {prefix_prod}")

    # 初始值（Python 3.8+）
    with_init = list(itertools.accumulate(nums, operator.add, initial=100))
    print(f"  initial=100:  {with_init}")

    # 实际场景：股票历史最高价（running max）
    prices = [10, 8, 12, 11, 15, 9, 14]
    running_max = list(itertools.accumulate(prices, max))
    print(f"  股价:           {prices}")
    print(f"  历史最高:       {running_max}")


def main():
    """顺序运行本阶段全部 demo"""
    demo05_compress()
    demo06_starmap()
    demo07_accumulate()


if __name__ == "__main__":
    main()
