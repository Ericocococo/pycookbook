"""functools.lru_cache 基础 —— 斐波那契、cache_info 与 maxsize

Python 3.12。
运行: python lru_cache_basics.py（也可由 03_lru_cache.py 顺序调用）

lru_cache(maxsize=128)：最近最少使用缓存。
相同参数调用时直接返回缓存值，不重复计算。
参数必须可哈希（不能是 list / dict）。

@cache（Python 3.9+）= @lru_cache(maxsize=None)，无上限缓存。

演示：
  ① 最基本用法：斐波那契加速
  ② cache_info() 和 cache_clear()
  ③ maxsize 的影响：有限缓存 vs 无限缓存
"""

import functools
import time


# ---------------------------------------------------------------------------
# ① 最基本用法
# ---------------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def fib_cached(n: int) -> int:
    """带缓存的斐波那契（记忆化递归）"""
    if n < 2:
        return n
    return fib_cached(n - 1) + fib_cached(n - 2)


def fib_naive(n: int) -> int:
    """无缓存的斐波那契（指数复杂度）"""
    if n < 2:
        return n
    return fib_naive(n - 1) + fib_naive(n - 2)


def demo01_basic():
    """① lru_cache 让递归从指数变线性"""
    print("① lru_cache 斐波那契")

    t0 = time.perf_counter()
    r1 = fib_naive(35)
    t1 = time.perf_counter()
    print(f"  无缓存 fib(35) = {r1:>10,}  耗时 {(t1-t0)*1000:.1f} ms")

    fib_cached.cache_clear()            # 确保从空缓存开始
    t0 = time.perf_counter()
    r2 = fib_cached(35)
    t1 = time.perf_counter()
    print(f"  有缓存 fib(35) = {r2:>10,}  耗时 {(t1-t0)*1000:.3f} ms")

    # 大数（无缓存会超时）
    print(f"  fib(200) = {fib_cached(200)}")


# ---------------------------------------------------------------------------
# ② cache_info 和 cache_clear
# ---------------------------------------------------------------------------

@functools.lru_cache(maxsize=4)
def slow_square(n: int) -> int:
    """模拟耗时计算"""
    time.sleep(0.001)
    return n * n


def demo02_cache_info():
    """② cache_info() 查看命中率，cache_clear() 清空"""
    print("\n② cache_info / cache_clear")

    slow_square.cache_clear()

    for n in [1, 2, 3, 1, 2, 4, 5, 1]:   # 5 不在 maxsize=4 的窗口里
        result = slow_square(n)
        info = slow_square.cache_info()
        print(f"  square({n}) = {result:3d}  "
              f"hits={info.hits}  misses={info.misses}  "
              f"currsize={info.currsize}/{info.maxsize}")

    # CacheInfo 是一个 namedtuple
    info = slow_square.cache_info()
    print(f"\n  最终 CacheInfo: {info}")
    hit_rate = info.hits / (info.hits + info.misses) * 100 if (info.hits + info.misses) else 0
    print(f"  命中率: {hit_rate:.1f}%")

    slow_square.cache_clear()
    print(f"  清空后 currsize = {slow_square.cache_info().currsize}")


# ---------------------------------------------------------------------------
# ③ maxsize 对比
# ---------------------------------------------------------------------------

def demo03_maxsize():
    """③ maxsize=None 无上限 vs 有上限"""
    print("\n③ maxsize 影响")

    @functools.lru_cache(maxsize=2)
    def tiny_cache(n):
        return n * 10

    # 缓存容量只有 2，访问第三个不同值时会淘汰最旧的
    for n in [1, 2, 3, 1]:
        tiny_cache(n)
        print(f"  tiny_cache({n})  currsize={tiny_cache.cache_info().currsize}")

    # @cache 等价于 @lru_cache(maxsize=None)
    @functools.cache
    def unlimited(n):
        return n * 100

    for n in range(5):
        unlimited(n)
    print(f"\n  @cache currsize={unlimited.cache_info().currsize}  maxsize={unlimited.cache_info().maxsize}")


def main():
    """顺序运行本阶段全部 demo"""
    demo01_basic()
    demo02_cache_info()
    demo03_maxsize()


if __name__ == "__main__":
    main()
