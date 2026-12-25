# 04_bar_engine —— 逐 bar 回测引擎

ntrade 架构学习第 4 步：从最简 for 循环逐步抽象出引擎类，并给出真实撮合时序口径。学习路线见[ntrade README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_simplest_loop.py](01_simplest_loop.py) | 最简逐 bar 回测与均线策略，用切片截断行情防止未来函数 |
| [02_engine_class.py](02_engine_class.py) | Engine 类拆分数据加载、驱动与结果收集，双标的轮动策略与 pull 方向取数 |
| [03_matching_timing.py](03_matching_timing.py) | 撮合口径对比与真实时序：挂单次日开盘撮合、市价与限价判定、当日有效单作废 |
| [simple_engine.py](simple_engine.py) | 01 的内部模块：模拟行情 BARS、均线策略 my_strategy 与最简 run_backtest（不单独运行） |
| [engine_model.py](engine_model.py) | 02 的内部模块：SimpleBroker 交易撮合与 BacktestEngine 逐 bar 驱动（不单独运行） |
| [rotation_strategy.py](rotation_strategy.py) | 02 的内部模块：双标的轮动策略 dual_ma_strategy（不单独运行） |
| [matching_engine.py](matching_engine.py) | 03 的内部模块：BARS、decide 与 run_same_day_close / run_pending_queue 两种口径（不单独运行） |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
python 11_projects/01_ntrade_arch_demo/04_bar_engine/01_simplest_loop.py
python 11_projects/01_ntrade_arch_demo/04_bar_engine/02_engine_class.py
python 11_projects/01_ntrade_arch_demo/04_bar_engine/03_matching_timing.py
```

注意：[01_simplest_loop.py](01_simplest_loop.py) 与 [02_engine_class.py](02_engine_class.py) 采用当日收盘成交的教学简化，真实口径以 [03_matching_timing.py](03_matching_timing.py) 为准。

表格中的内部模块仅被入口脚本导入，不单独运行。
