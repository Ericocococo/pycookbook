"""itertools 组合数学基础 —— product 笛卡尔积

Python 3.12。
运行: python combinatoric_product.py（也可由 03_combinatoric.py 顺序调用）

组合数学工具都是惰性生成器，按字典序输出，不产生中间 list。

演示：
  ① product：笛卡尔积（嵌套 for 循环的惰性等价）
  ② product(repeat=n)：自笛卡尔积
"""

import itertools


# ---------------------------------------------------------------------------
# ① product
# ---------------------------------------------------------------------------

def demo01_product():
    """① product(*iterables)：笛卡尔积，等价于嵌套 for"""
    print("① product 笛卡尔积")

    suits = ["♠", "♥", "♦", "♣"]
    ranks = ["A", "2", "3"]

    cards = list(itertools.product(ranks, suits))
    print(f"  ranks × suits ({len(cards)} 张):")
    for card in cards[:8]:
        print(f"    {card[0]}{card[1]}", end="  ")
    print("  ...")

    # 三维笛卡尔积
    coords = list(itertools.product([0, 1], [0, 1], [0, 1]))
    print(f"\n  3D 坐标 2×2×2 ({len(coords)} 个): {coords}")


# ---------------------------------------------------------------------------
# ② product repeat
# ---------------------------------------------------------------------------

def demo02_product_repeat():
    """② product(iterable, repeat=n)：自笛卡尔积 n 次"""
    print("\n② product repeat（自笛卡尔积）")

    # 等价于 product(it, it, it, ...) n 次
    bits = list(itertools.product([0, 1], repeat=3))
    print(f"  2位×3 = 所有3位二进制数 ({len(bits)} 个): {bits}")

    # DNA 序列（4碱基，长度2）
    dna2 = list(itertools.product("ACGT", repeat=2))
    print(f"  DNA 2聚体 ({len(dna2)} 种): {[''.join(p) for p in dna2]}")

    # 总数 = len(iterable) ** repeat
    print(f"  len('ACGT')**3 = {len('ACGT')**3} 种 3聚体")


def main():
    """顺序运行本阶段全部 demo"""
    demo01_product()
    demo02_product_repeat()


if __name__ == "__main__":
    main()
