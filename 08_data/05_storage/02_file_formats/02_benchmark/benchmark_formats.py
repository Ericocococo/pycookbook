"""各文件格式的写 / 读基准函数。

Python 3.12 | 依赖：pandas pyarrow openpyxl（HDF5 可选 h5py）| 可单独运行：python benchmark_formats.py
"""

import pickle

import pandas as pd

from benchmark_data import DATA_DIR, _size_kb, _timeit, df

# ---------------------------------------------------------------------------
# 各格式的写 / 读 函数
# ---------------------------------------------------------------------------

def _bench_csv(path):
    write = _timeit(lambda: df.to_csv(path, index=False))
    read  = _timeit(lambda: pd.read_csv(path))
    return write, read, _size_kb(path)


def _bench_json(path):
    write = _timeit(lambda: df.to_json(path, orient="records", date_format="iso"))
    read  = _timeit(lambda: pd.read_json(path, orient="records"))
    return write, read, _size_kb(path)


def _bench_parquet_snappy(path):
    write = _timeit(lambda: df.to_parquet(path, compression="snappy", index=False))
    read  = _timeit(lambda: pd.read_parquet(path))
    return write, read, _size_kb(path)


def _bench_parquet_zstd(path):
    write = _timeit(lambda: df.to_parquet(path, compression="zstd", index=False))
    read  = _timeit(lambda: pd.read_parquet(path))
    return write, read, _size_kb(path)


def _bench_feather(path):
    write = _timeit(lambda: df.to_feather(path))
    read  = _timeit(lambda: pd.read_feather(path))
    return write, read, _size_kb(path)


def _bench_excel(path):
    # Excel 很慢，只跑 1 次
    write = _timeit(lambda: df.to_excel(path, index=False, engine="openpyxl"), repeat=1)
    read  = _timeit(lambda: pd.read_excel(path, engine="openpyxl"), repeat=1)
    return write, read, _size_kb(path)


def _bench_pickle(path):
    write = _timeit(lambda: path.write_bytes(pickle.dumps(df, protocol=pickle.HIGHEST_PROTOCOL)))
    read  = _timeit(lambda: pickle.loads(path.read_bytes()))
    return write, read, _size_kb(path)


def _bench_hdf5_h5py(path):
    """h5py 存纯数值数组（字符串列需先编码，典型用法是 ML 特征矩阵）"""
    try:
        import h5py
        # h5py 不支持 object dtype（字符串），只存数值列
        num_df = df[["close", "volume"]].copy()
        # 字符串列编码为整数
        sym_codes = pd.Categorical(df["symbol"]).codes.astype("int32")
        cat_codes = pd.Categorical(df["category"]).codes.astype("int32")
        arr_close  = num_df["close"].to_numpy(dtype="float32")
        arr_volume = num_df["volume"].to_numpy(dtype="int64")

        def write():
            with h5py.File(path, "w") as f:
                f.create_dataset("close",    data=arr_close,   compression="gzip")
                f.create_dataset("volume",   data=arr_volume,  compression="gzip")
                f.create_dataset("symbol",   data=sym_codes,   compression="gzip")
                f.create_dataset("category", data=cat_codes,   compression="gzip")

        def read():
            with h5py.File(path, "r") as f:
                return {k: f[k][:] for k in f.keys()}

        w = _timeit(write)
        r = _timeit(read)
        return w, r, _size_kb(path)
    except ImportError:
        return None, None, None


def main():
    """单独运行：只对 CSV 做一次写/读冒烟。"""
    w, r, size = _bench_csv(DATA_DIR / "data.csv")
    print(f"CSV 冒烟：写 {w*1000:.1f} ms，读 {r*1000:.1f} ms，大小 {size:.1f} KB")


if __name__ == "__main__":
    main()
