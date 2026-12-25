"""基准测试结果汇总：排名、列裁剪对比与选型结论。

Python 3.12 | 依赖：pandas | 可单独运行：python benchmark_report.py
单独运行时若 data/ 下已有测试文件，会做列裁剪对比并打印结论。
"""

import pandas as pd

from benchmark_data import DATA_DIR, _timeit


def _print_summary(results):
    if not results:
        return

    by_write = sorted(results, key=lambda x: x[1])
    by_read  = sorted(results, key=lambda x: x[2])
    by_size  = sorted(results, key=lambda x: x[3])

    print("排名（越小越好）")
    print(f"  写速度: {' > '.join(r[0] for r in by_write)}")
    print(f"  读速度: {' > '.join(r[0] for r in by_read)}")
    print(f"  文件大小: {' > '.join(r[0] for r in by_size)}")


def _print_column_read(data_dir):
    """列裁剪对比：Parquet vs CSV 只读 2 列"""
    print("\n列裁剪对比（只读 close + volume 2列）")
    parquet_path = data_dir / "data_zstd.parquet"
    csv_path     = data_dir / "data.csv"

    if parquet_path.exists():
        t = _timeit(lambda: pd.read_parquet(parquet_path, columns=["close", "volume"]))
        print(f"  Parquet(zstd) 列裁剪: {t*1000:.1f} ms")

    if csv_path.exists():
        t = _timeit(lambda: pd.read_csv(csv_path, usecols=["close", "volume"]))
        print(f"  CSV           列裁剪: {t*1000:.1f} ms")
        t2 = _timeit(lambda: pd.read_csv(csv_path))
        print(f"  CSV           全列读: {t2*1000:.1f} ms  （CSV 列裁剪几乎无收益，仍要扫全文件）")

    print("""
结论
  读写速度：  Feather ≈ Pickle > Parquet > HDF5 > CSV > JSON >> Excel
  文件大小：  Parquet(zstd) < HDF5 < Parquet(snappy) < Feather < Pickle < CSV < JSON < Excel
  列裁剪：    Parquet 优势显著（只扫需要的列）；CSV/JSON 无论读几列都要扫全文件

选型建议
  通用交换 / 给别人         → CSV / JSON
  报表 / 有样式 / 多 Sheet  → Excel
  大数据分析 / 数据湖        → Parquet + zstd（兼顾压缩率与速度）
  进程间临时中转             → Feather（最快，但版本兼容弱）
  科学计算 / 多维数组        → HDF5（h5py）/ NPZ
  Python 对象持久化         → Pickle（仅内部，不跨语言）
""")


def main():
    _print_column_read(DATA_DIR)


if __name__ == "__main__":
    main()
