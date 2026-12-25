"""基准测试数据与计时辅助：生成 10 万行 × 5 列混合类型数据。

Python 3.12 | 依赖：numpy pandas | 可单独运行：python benchmark_data.py
"""

import pathlib
import time

import numpy as np
import pandas as pd

DATA_DIR = pathlib.Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

N = 100_000
rng = np.random.default_rng(42)
df = pd.DataFrame({
    "date":     pd.date_range("2020-01-01", periods=N, freq="min"),
    "symbol":   rng.choice(["AAPL", "MSFT", "GOOG", "AMZN", "TSLA"], N),
    "close":    rng.uniform(100, 500, N).round(4),
    "volume":   rng.integers(100_000, 10_000_000, N),
    "category": rng.choice(["A", "B", "C", "D"], N),
})


def _timeit(func, repeat=3):
    """多次执行取最小值（排除抖动）"""
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        func()
        times.append(time.perf_counter() - t0)
    return min(times)


def _size_kb(path):
    return path.stat().st_size / 1024


def main():
    print(f"测试数据：{N:,} 行 × {df.shape[1]} 列")
    print(f"列：{', '.join(df.columns)}")


if __name__ == "__main__":
    main()
