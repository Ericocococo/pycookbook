# 性能基准

| 文件 | 内容 |
|------|------|
| [01_benchmark.py](01_benchmark.py) | 入口：10 万行 × 5 列，各格式写速 / 读速 / 文件大小 / 列裁剪横向对比 |
| [benchmark_data.py](benchmark_data.py) | 测试数据 + 计时辅助，可单独运行 |
| [benchmark_formats.py](benchmark_formats.py) | 各格式写 / 读基准函数，可单独运行（CSV 冒烟） |
| [benchmark_report.py](benchmark_report.py) | 排名汇总、列裁剪对比与选型结论，可单独运行 |
| [benchmark_runner.py](benchmark_runner.py) | 主流程编排，单独运行等价于完整基准 |

运行：`python 01_benchmark.py`

## 阶段模块

### benchmark_data.py

- 运行：`python benchmark_data.py`
- 内容：生成 10 万行 × 5 列测试数据，打印行数、列数与列名。
- 输出：`测试数据：100,000 行 × 5 列`。

### benchmark_formats.py

- 运行：`python benchmark_formats.py`
- 内容：定义 CSV / JSON / Excel / Parquet / Feather / Pickle / HDF5 的写读基准函数；单独运行只对 CSV 做一次写读冒烟。
- 输出：`CSV 冒烟：写 … ms，读 … ms，大小 … KB`。

### benchmark_report.py

- 运行：`python benchmark_report.py`
- 内容：按写速 / 读速 / 文件大小排名（`_print_summary`）、Parquet 与 CSV 列裁剪对比及选型结论（`_print_column_read`）；单独运行只打印列裁剪对比与结论。
- 输出：`列裁剪对比`、`结论`、`选型建议`。

### benchmark_runner.py

- 运行：`python benchmark_runner.py`
- 内容：遍历 `FORMATS` 执行全部基准并输出表格、排名与结论，单独运行结果与 `01_benchmark.py` 一致。
- 输出：格式对比表、排名、列裁剪对比与结论。

## 依赖安装

```bash
pip install pandas pyarrow openpyxl   # 基础（CSV/JSON/Excel/Parquet/Feather）
pip install h5py                      # HDF5 支持（缺少则该行显示"跳过"）
```

缺少某个依赖时，对应格式会跳过并提示安装命令，不影响其他格式的测试：

```text
HDF5(h5py+gzip)    跳过（未安装依赖：pip install h5py）
```
