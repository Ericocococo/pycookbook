"""itertools 组合数学 —— permutations / combinations / combinations_with_replacement

Python 3.12。
运行: python combinatoric_selection.py（也可由 03_combinatoric.py 顺序调用）

演示：
  ③ permutations：全排列（有序，无重复取）
  ④ combinations：组合（无序，无重复取）
  ⑤ combinations_with_replacement：允许重复取的组合
"""

import itertools
import math


# ---------------------------------------------------------------------------
# ③ permutations
# ---------------------------------------------------------------------------

def demo03_permutations():
    """③ permutations(iterable, r=None)：全排列，r 省略则取全部"""
    print("\n③ permutations 全排列")

    items = ["A", "B", "C"]

    # r=None：取所有元素的全排列（n! 种）
    all_perms = list(itertools.permutations(items))
    print(f"  permutations(['A','B','C'])  {len(all_perms)}种 ({math.factorial(3)}!): {all_perms}")

    # r=2：取 2 个的有序排列（A_n^r = n!/(n-r)!）
    perms2 = list(itertools.permutations(items, 2))
    print(f"  permutations(['A','B','C'],2) {len(perms2)}种: {perms2}")

    # 注意：(A, B) 和 (B, A) 是不同的排列
    print(f"  ('A','B') 和 ('B','A') 都在里面: {('A','B') in perms2 and ('B','A') in perms2}")


# ---------------------------------------------------------------------------
# ④ combinations
# ---------------------------------------------------------------------------

def demo04_combinations():
    """④ combinations(iterable, r)：组合，无序无重复"""
    print("\n④ combinations 组合")

    items = ["A", "B", "C", "D"]

    # C(4, 2) = 6 种
    combs2 = list(itertools.combinations(items, 2))
    print(f"  combinations(4取2) {len(combs2)}种: {combs2}")

    # C(4, 3) = 4 种
    combs3 = list(itertools.combinations(items, 3))
    print(f"  combinations(4取3) {len(combs3)}种: {combs3}")

    # 与 permutations 的区别：(A,B) 和 (B,A) 视为同一组合
    all_combs = list(itertools.combinations("ABCD", 2))
    print(f"  ('A','B') in combs: {('A','B') in all_combs}")
    print(f"  ('B','A') in combs: {('B','A') in all_combs}")

    # 实际场景：所有可能的配对（社交/比赛）
    players = ["Alice", "Bob", "Carol", "Dave"]
    matches = list(itertools.combinations(players, 2))
    print(f"\n  循环赛对阵 ({len(matches)} 场):")
    for m in matches:
        print(f"    {m[0]} vs {m[1]}")


# ---------------------------------------------------------------------------
# ⑤ combinations_with_replacement
# ---------------------------------------------------------------------------

def demo05_cwr():
    """⑤ combinations_with_replacement：允许同一元素重复取"""
    print("\n⑤ combinations_with_replacement")

    items = ["A", "B", "C"]

    # 允许重复：(A, A) (A, B) (A, C) (B, B) (B, C) (C, C)
    cwr = list(itertools.combinations_with_replacement(items, 2))
    print(f"  CWR(3取2) {len(cwr)}种: {cwr}")

    # 与 combinations 对比
    combs = list(itertools.combinations(items, 2))
    print(f"  C(3取2)   {len(combs)}种: {combs}")

    # 实际场景：零钱组合（面值 1, 2, 5，取 3 枚，面值可重复）
    coins = [1, 2, 5]
    combos = [(c, sum(c)) for c in itertools.combinations_with_replacement(coins, 3)]
    print(f"\n  3枚硬币组合（面值可重复）:")
    for combo, total in combos:
        print(f"    {combo} → 合计 {total}")


def main():
    """顺序运行本阶段全部 demo"""
    demo03_permutations()
    demo04_combinations()
    demo05_cwr()


if __name__ == "__main__":
    main()
