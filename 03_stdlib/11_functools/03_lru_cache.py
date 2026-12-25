"""functools.lru_cache / cache —— 结果缓存

Python 3.12。
运行: python 03_lru_cache.py

lru_cache(maxsize=128)：最近最少使用缓存。
相同参数调用时直接返回缓存值，不重复计算。
参数必须可哈希（不能是 list / dict）。

@cache（Python 3.9+）= @lru_cache(maxsize=None)，无上限缓存。

演示：
  ① 最基本用法：斐波那契加速
  ② cache_info() 和 cache_clear()
  ③ maxsize 的影响：有限缓存 vs 无限缓存
  ④ 参数限制：必须可哈希
  ⑤ 实际场景 A：记忆化递归（树路径计数）
  ⑥ 实际场景 B：昂贵计算结果的缓存
  ⑦ 注意：lru_cache 不适合有副作用或非纯函数

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-③ lru_cache_basics.py
  ④-⑦ lru_cache_scenarios.py
"""
import lru_cache_basics
import lru_cache_scenarios


if __name__ == "__main__":
    lru_cache_basics.main()
    lru_cache_scenarios.main()
