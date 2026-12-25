"""基准测试主流程：遍历格式、打印表格并输出汇总。

Python 3.12 | 依赖：pandas pyarrow openpyxl（HDF5 可选 h5py）| 可单独运行：python benchmark_runner.py
"""

from benchmark_data import DATA_DIR, N
from benchmark_formats import (
    _bench_csv,
    _bench_excel,
    _bench_feather,
    _bench_hdf5_h5py,
    _bench_json,
    _bench_parquet_snappy,
    _bench_parquet_zstd,
    _bench_pickle,
)
from benchmark_report import _print_column_read, _print_summary

# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

FORMATS = [
    ("CSV",             "data.csv",           _bench_csv),
    ("JSON",            "data.json",          _bench_json),
    ("Excel",           "data.xlsx",          _bench_excel),
    ("Parquet(snappy)", "data_snappy.parquet", _bench_parquet_snappy),
    ("Parquet(zstd)",   "data_zstd.parquet",  _bench_parquet_zstd),
    ("Feather",         "data.feather",       _bench_feather),
    ("Pickle",          "data.pkl",           _bench_pickle),
    ("HDF5(h5py+gzip)", "data.h5",            _bench_hdf5_h5py),
]


def run_benchmark():
    print(f"基准测试：{N:,} 行 × 5 列（date/str/float/int/str）\n")
    print(f"{'格式':<20} {'写(ms)':>9} {'读(ms)':>9} {'大小(KB)':>10} {'压缩率':>8}")
    print("-" * 62)

    results = []
    csv_size = None

    for name, filename, bench_fn in FORMATS:
        path = DATA_DIR / filename
        try:
            w, r, size = bench_fn(path)
        except Exception as e:
            print(f"  {name:<18} 跳过（{e}）")
            continue

        if w is None:
            install_hint = {
                "HDF5(h5py+gzip)": "pip install h5py",
            }.get(name, "pip install <依赖>")
            print(f"  {name:<18} 跳过（未安装依赖：{install_hint}）")
            continue

        if name == "CSV":
            csv_size = size

        ratio = f"{size / csv_size:.1%}" if csv_size else "-"
        print(f"  {name:<18} {w*1000:>9.1f} {r*1000:>9.1f} {size:>10.1f} {ratio:>8}")
        results.append((name, w, r, size))

    print()
    _print_summary(results)
    _print_column_read(DATA_DIR)


def main():
    run_benchmark()


if __name__ == "__main__":
    main()
