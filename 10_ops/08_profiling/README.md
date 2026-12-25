# 性能分析（Profiling）

定位 Python 程序慢在哪里：函数级 → 行级 → 可视化。

| 文件 | 内容 |
|------|------|
| [01_cprofile.py](01_cprofile.py) | cProfile + pstats：字段说明、run/Profile对象/context manager、过滤、调用关系、保存合并、与 timeit 对比（入口，按序调用各阶段） |
| [explain_stats_fields.py](explain_stats_fields.py) | ① 输出字段说明：读懂 ncalls / tottime / cumtime 等列（可单独运行） |
| [profile_control.py](profile_control.py) | ②③ cProfile.run 与 Profile 对象 / context manager（可单独运行） |
| [stats_filtering.py](stats_filtering.py) | ④⑤ pstats 过滤与调用关系（可单独运行） |
| [save_and_compare.py](save_and_compare.py) | ⑥⑦ 保存 / 重定向 / 合并，与 timeit 对比（可单独运行） |

## 阶段模块

示例工作负载定义在入口 `01_cprofile.py`，各阶段模块按名复用，单独运行的报表定位与完整入口一致。

### explain_stats_fields.py

- 运行：`python explain_stats_fields.py`
- 内容：对 `main_workflow()` 做一次采集，打印 `sort=tottime` 报表并逐列解释字段含义（①）。
- 输出：`① 输出字段说明` 及字段说明文本。

### profile_control.py

- 运行：`python profile_control.py`
- 内容：演示 `cProfile.run` 直接打印（②）与 `Profile` 对象 / `with` 上下文管理器（③）。
- 输出：`② cProfile.run（直接打印）`、`③ Profile 对象 + context manager` 两段报表。

### stats_filtering.py

- 运行：`python stats_filtering.py`
- 内容：演示 `print_stats` 的文件名 / 函数名 / 百分比过滤（④）与 `print_callers` / `print_callees`（⑤）。
- 输出：`④ pstats 过滤`、`⑤ 调用关系` 两段报表。

### save_and_compare.py

- 运行：`python save_and_compare.py`
- 内容：保存 `data/run1.prof`、`data/run2.prof`，重定向输出到字符串并合并两次运行（⑥）；对比 `timeit` 精确计时（⑦）。
- 输出：`⑥ 保存 / 重定向 / 合并`、`⑦ cProfile vs timeit`。

## 工具选型

```text
工具             类型       适合场景
-----------      -------    ----------------------------
cProfile         标准库     整体分析，找慢在哪个函数（入门首选）
pstats           标准库     读取 cProfile 结果并格式化（配套使用）
timeit           标准库     精确测量单个表达式
line_profiler    第三方     行级分析，cProfile 定位后再细看
memory_profiler  第三方     内存占用分析
snakeviz         第三方     .prof 文件可视化（火焰图）
py-spy           第三方     生产环境采样，零侵入
```

## 典型工作流

```bash
# 1. 先用 cProfile 找到慢函数
python -m cProfile -o result.prof script.py

# 2. 可视化确认调用链
snakeviz result.prof

# 3. 对慢函数做行级分析（需安装 line_profiler）
pip install line-profiler
kernprof -l -v script.py   # 在函数上加 @profile 装饰器
```

## 输出字段速查

```text
ncalls   调用次数
tottime  自身耗时（不含子函数）← 找真正热点
cumtime  含子函数的累计耗时   ← 找慢调用链
```

## 安装

```bash
pip install snakeviz        # 可视化（强烈推荐）
pip install line-profiler   # 行级分析
```
