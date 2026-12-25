# 06_mini_backtest —— 最小可运行回测框架

ntrade 架构学习第 6 步：把前五阶段的全局上下文、ABC 工厂、Mixin、逐 bar 引擎与适配器组合成能跑策略的最小回测框架。学习路线见[ntrade README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_run_backtest.py](01_run_backtest.py) | 完整回测流程入口，创建配置、工厂创建上下文、运行均线策略并打印成交与净值，建议第一步先跑 |
| [02_t1_semantics.py](02_t1_semantics.py) | 不跑引擎，直接操作 broker 演示挂单买入、次日撮合、T+1 拒卖与换日卖出的四天场景 |
| [api.py](api.py) | 模块级 API，转发行情、交易日、下单、资金与持仓查询，策略唯一入口，内部模块不单独运行 |
| [base_contracts.py](base_contracts.py) | BaseDataProvider 与 BaseBroker 抽象基类（内部模块，不单独运行） |
| [backtest_impl.py](backtest_impl.py) | 回测数据实现，包含模拟行情、MarketMixin 与 CalendarMixin 组装、BacktestDataProvider（Broker 已拆至 broker.py） |
| [broker.py](broker.py) | 回测交易代理 BacktestBroker，挂单次日撮合与 T+1 可卖限制（内部模块，不单独运行） |
| [context.py](context.py) | 线程本地上下文、BacktestConfig 与 TradeContext 工厂（抽象基类见 base_contracts.py） |
| [engine.py](engine.py) | BacktestEngine 逐 bar 驱动策略，依次推进 bar、换日登记、撮合昨日挂单、调用策略 |

## 运行

仅用标准库，Python 3.12。多文件互相 import，按上级 README 要求进入本目录执行（Git Bash）：

```bash
cd 11_projects/01_ntrade_arch_demo/06_mini_backtest
python 01_run_backtest.py
python 02_t1_semantics.py
```

注意：行情为 `FAKE_MARKET_DATA` 内置模拟数据，非真实行情。表格中的内部模块仅被入口脚本导入，不单独运行。
