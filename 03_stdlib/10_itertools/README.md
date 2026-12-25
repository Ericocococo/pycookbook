# itertools — 迭代器工具箱

`itertools` 提供高效的迭代器构建块，全部返回迭代器（惰性），不产生中间列表。
组合使用可以写出简洁、高性能的数据流处理管道。

| 文件 | 内容 |
|------|------|
| [01_infinite.py](01_infinite.py) | `count`/`cycle`/`repeat`：无穷迭代器，配合 `islice` 截断 |
| [02_finite.py](02_finite.py) | `chain`/`islice`/`takewhile`/`dropwhile`/`zip_longest`/`accumulate` 等 |
| [03_combinatoric.py](03_combinatoric.py) | `product`/`permutations`/`combinations`/`combinations_with_replacement` |
| [infinite_basics.py](infinite_basics.py) | 阶段模块（可单独运行）：`01_infinite.py` 的①-④，`count`/`cycle`/`repeat` 与 `islice` 截断 |
| [infinite_scenarios.py](infinite_scenarios.py) | 阶段模块（可单独运行）：`01_infinite.py` 的⑤-⑥，唯一 ID 生成器与轮询调度 |
| [finite_chain_zip.py](finite_chain_zip.py) | 阶段模块（可单独运行）：`02_finite.py` 的①-④，`chain`/`takewhile`/`dropwhile`/`zip_longest` |
| [finite_compress_accumulate.py](finite_compress_accumulate.py) | 阶段模块（可单独运行）：`02_finite.py` 的⑤-⑦，`compress`/`starmap`/`accumulate` |
| [finite_groupby_pipeline.py](finite_groupby_pipeline.py) | 阶段模块（可单独运行）：`02_finite.py` 的⑧-⑩，`groupby`/`pairwise`/日志分析管道 |
| [combinatoric_product.py](combinatoric_product.py) | 阶段模块（可单独运行）：`03_combinatoric.py` 的①-②，`product` 与 `product(repeat=n)` |
| [combinatoric_selection.py](combinatoric_selection.py) | 阶段模块（可单独运行）：`03_combinatoric.py` 的③-⑤，`permutations`/`combinations`/`combinations_with_replacement` |
| [combinatoric_scenarios.py](combinatoric_scenarios.py) | 阶段模块（可单独运行）：`03_combinatoric.py` 的⑥-⑦，测试参数矩阵与受限字符集枚举 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
# 入口脚本（按原顺序调用各阶段模块）
python 01_infinite.py
python 02_finite.py
python 03_combinatoric.py
# 阶段模块（可单独运行）
python infinite_basics.py
python infinite_scenarios.py
python finite_chain_zip.py
python finite_compress_accumulate.py
python finite_groupby_pipeline.py
python combinatoric_product.py
python combinatoric_selection.py
python combinatoric_scenarios.py
```

### infinite_basics.py

- 作用：`count`/`cycle`/`repeat` 三种无穷迭代器，以及用 `islice` 截断和保持迭代器状态。
- 运行：`python infinite_basics.py`
- 预期输出：各演示打印截取后的前若干个元素；④ 第二次 `islice` 从第一次结束处继续取 6..10。

### infinite_scenarios.py

- 作用：`count` 生成带前缀自增 ID，`cycle` 在多个 Worker 间轮询分配任务。
- 运行：`python infinite_scenarios.py`
- 预期输出：三行 `ORD-000001 USR-000001` 等；6 个任务依次分配给 Worker-1/2/3。

### finite_chain_zip.py

- 作用：`chain` 串联/展开、`takewhile`/`dropwhile` 处理前缀、`zip_longest` 补齐缺失值。
- 运行：`python finite_chain_zip.py`
- 预期输出：各演示打印对应列表；三列 `zip_longest` 用 `'-'` 补齐。

### finite_compress_accumulate.py

- 作用：`compress` 按掩码过滤、`starmap` 解包参数、`accumulate` 前缀和/前缀积/历史最高。
- 运行：`python finite_compress_accumulate.py`
- 预期输出：对应过滤、格式化与累积结果；`initial=100` 序列以 100 开头。

### finite_groupby_pipeline.py

- 作用：`groupby` 连续分组与按日期汇总、`pairwise` 相邻差分、组合多种工具的日志分析管道。
- 运行：`python finite_groupby_pipeline.py`
- 预期输出：按首字母/日期分组统计、差分 `[2, 3, 4, 5]`、ERROR 日志过滤并编号；日期合计前带 `¥`。

### combinatoric_product.py

- 作用：`product` 二维/三维笛卡尔积与 `product(repeat=n)` 自笛卡尔积。
- 运行：`python combinatoric_product.py`
- 预期输出：12 张扑克牌、8 个 3D 坐标、3 位二进制数、16 种 DNA 2 聚体。

### combinatoric_selection.py

- 作用：`permutations` 全排列、`combinations` 组合与 `combinations_with_replacement` 可重复组合。
- 运行：`python combinatoric_selection.py`
- 预期输出：6 种全排列、6 种有序二元排列、4 取 2/3 组合、循环赛对阵及 3 枚硬币面值组合。

### combinatoric_scenarios.py

- 作用：用 `product` 生成参数矩阵、`combinations` 生成两两交叉测试，用小字符集演示枚举数量级。
- 运行：`python combinatoric_scenarios.py`
- 预期输出：24 个参数组合及前 5 个用例、6 对功能交叉、3 字符长度 2 共 9 种密码及两种规模估算。

## 核心概念

| 函数 | 一句话 |
|------|--------|
| `count(n, step)` | 从 n 开始以 step 为步长无穷递增 |
| `cycle(it)` | 无限循环一个序列 |
| `repeat(x, n)` | 重复 x，n 次（省略 n 则无限） |
| `chain(*its)` | 依次串联多个迭代器 |
| `islice(it, stop)` | 切片（不支持负索引） |
| `takewhile(pred, it)` | 取满足条件的前缀，首次失败就停 |
| `dropwhile(pred, it)` | 跳过满足条件的前缀，首次失败后全取 |
| `zip_longest(*its, fillvalue)` | 以最长者为准，短的补 fillvalue |
| `accumulate(it, func)` | 累积中间值序列（默认加法） |
| `product(*its, repeat)` | 笛卡尔积 |
| `permutations(it, r)` | 全排列 |
| `combinations(it, r)` | 组合（无重复，有序） |

## 核心速查

```python
import itertools as it

# 无穷 → 用 islice 截断
list(it.islice(it.count(10, 2), 5))   # [10, 12, 14, 16, 18]
list(it.islice(it.cycle("AB"), 5))    # ['A', 'B', 'A', 'B', 'A']

# 串联 + 切片
list(it.chain([1, 2], [3, 4], [5]))   # [1, 2, 3, 4, 5]

# 累积
list(it.accumulate([1, 2, 3, 4]))     # [1, 3, 6, 10]

# 组合数学
list(it.product("AB", repeat=2))      # [('A','A'),('A','B'),('B','A'),('B','B')]
list(it.combinations("ABC", 2))       # [('A','B'),('A','C'),('B','C')]
```
