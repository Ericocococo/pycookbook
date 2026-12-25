"""itertools 有限迭代器实战 —— groupby / pairwise / 日志分析管道

Python 3.12。
运行: python finite_groupby_pipeline.py（也可由 02_finite.py 顺序调用）

演示：
  ⑧ groupby：按键分组（需先排序）
  ⑨ pairwise：相邻元素对（Python 3.10+）
  ⑩ 实际场景：日志分析管道
"""

import itertools


# ---------------------------------------------------------------------------
# ⑧ groupby
# ---------------------------------------------------------------------------

def demo08_groupby():
    """⑧ groupby：连续相同 key 的分组（必须先排序！）"""
    print("\n⑧ groupby")

    words = ["apple", "ant", "bear", "bee", "cat", "cherry"]

    # groupby 只合并连续相同 key 的元素——必须先按同一 key 排序
    words_sorted = sorted(words, key=lambda w: w[0])
    for letter, group in itertools.groupby(words_sorted, key=lambda w: w[0]):
        print(f"  {letter}: {list(group)}")

    # 实际场景：按日期汇总交易
    transactions = [
        {"date": "2024-01-01", "amount": 100},
        {"date": "2024-01-01", "amount": 200},
        {"date": "2024-01-02", "amount": 50},
        {"date": "2024-01-02", "amount": 150},
        {"date": "2024-01-03", "amount": 300},
    ]
    transactions.sort(key=lambda t: t["date"])
    print()
    for date, group in itertools.groupby(transactions, key=lambda t: t["date"]):
        daily = list(group)
        total = sum(t["amount"] for t in daily)
        print(f"  {date}: {len(daily)} 笔, 合计 ¥{total}")


# ---------------------------------------------------------------------------
# ⑨ pairwise（Python 3.10+）
# ---------------------------------------------------------------------------

def demo09_pairwise():
    """⑨ pairwise：相邻元素对"""
    print("\n⑨ pairwise（Python 3.10+）")

    data = [1, 3, 6, 10, 15]
    pairs = list(itertools.pairwise(data))
    print(f"  pairwise: {pairs}")

    # 计算相邻差分（等价 numpy.diff）
    diffs = [b - a for a, b in itertools.pairwise(data)]
    print(f"  差分:     {diffs}")


# ---------------------------------------------------------------------------
# ⑩ 实际场景：日志分析管道
# ---------------------------------------------------------------------------

def demo10_pipeline():
    """⑩ 实际场景：用 itertools 组合构建日志分析管道"""
    print("\n⑩ 日志分析管道")

    raw_logs = [
        "INFO  2024-01-01 10:00:01 用户登录 alice",
        "DEBUG 2024-01-01 10:00:02 会话建立",
        "ERROR 2024-01-01 10:00:03 数据库超时",
        "INFO  2024-01-01 10:00:04 用户登录 bob",
        "ERROR 2024-01-01 10:00:05 权限拒绝",
        "INFO  2024-01-01 10:00:06 用户退出 alice",
    ]

    # 只取 ERROR 日志（compress 按掩码）
    is_error = [line.startswith("ERROR") for line in raw_logs]
    errors = list(itertools.compress(raw_logs, is_error))
    print(f"  ERROR 日志:")
    for e in errors:
        print(f"    {e}")

    # 给错误编号（count + zip）
    numbered = list(zip(itertools.count(1), errors))
    print(f"  编号:")
    for n, e in numbered:
        print(f"    {n}. {e}")


def main():
    """顺序运行本阶段全部 demo"""
    demo08_groupby()
    demo09_pairwise()
    demo10_pipeline()


if __name__ == "__main__":
    main()
