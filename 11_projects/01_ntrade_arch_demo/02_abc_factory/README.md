# 02_abc_factory —— 抽象基类、工厂方法与延迟导入

ntrade 架构学习第 2 步：用抽象基类约束 provider 接口，再由配置 dataclass 与工厂方法按模式创建实现，并演示延迟导入。学习路线见[ntrade README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_abc_basics.py](01_abc_basics.py) | ABC 与 @abstractmethod 约束接口、BacktestProvider 与 LiveProvider 能力分级，以及缺失方法时无法实例化 |
| [02_factory_and_lazy_import.py](02_factory_and_lazy_import.py) | dataclass 配置、TradeContext.backtest 与 TradeContext.live 工厂方法，以及工厂内部的延迟导入 |
| [provider_abc.py](provider_abc.py) | 01 的内部模块：BaseProvider 抽象基类与 BacktestProvider、LiveProvider、BrokenProvider 实现（不单独运行） |
| [trade_factory.py](trade_factory.py) | 02 的内部模块：BacktestConfig 与 LiveConfig 配置、BaseProvider、回测/实盘 Provider 实现与 TradeContext 工厂（不单独运行） |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
python 11_projects/01_ntrade_arch_demo/02_abc_factory/01_abc_basics.py
python 11_projects/01_ntrade_arch_demo/02_abc_factory/02_factory_and_lazy_import.py
```

注意：实盘分支是教学桩，不连接真实 QMT 或交易接口，docstring 内有声明。

表格中的内部模块仅被入口脚本导入，不单独运行。
