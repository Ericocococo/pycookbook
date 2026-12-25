"""文件格式性能基准：写速度 / 读速度 / 文件大小横向对比

依赖:
  pip install pandas pyarrow openpyxl h5py
  # HDF5（pandas 方式）还需: pip install tables
Python 3.12。运行: python 02_benchmark.py

测试数据：10 万行 × 5 列（混合类型），接近真实业务数据。
结果因机器和磁盘不同而异，重点关注相对量级。

阶段模块（均可单独运行）：
    benchmark_data.py    测试数据 + 计时辅助
    benchmark_formats.py 各格式写 / 读基准函数
    benchmark_report.py  排名、列裁剪对比与选型结论
    benchmark_runner.py  主流程编排（单独运行等价于本脚本）
"""

from benchmark_runner import run_benchmark


def main():
    run_benchmark()


if __name__ == "__main__":
    main()
