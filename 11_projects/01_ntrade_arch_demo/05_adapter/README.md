# 05_adapter —— 策略适配器与双模式兼容

ntrade 架构学习第 5 步：用适配器把任意写法的策略包装成引擎固定协议，兼容单函数与 init+handlebar 两种模式，并自动探测模式。学习路线见[ntrade README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_strategy_protocol.py](01_strategy_protocol.py) | 适配器把普通策略函数包装成 IStrategy 协议对象，按 on_start、next、on_stop 生命周期驱动 |
| [02_dual_mode.py](02_dual_mode.py) | 适配器兼容 xtquant 风格单函数与 qmttools 风格 init+handlebar 两种写法，模式由构造参数手动指定 |
| [03_auto_detect.py](03_auto_detect.py) | 按函数名自动探测 single 与 lifecycle 模式，并用 inspect 内省 handlebar 是否声明 bar_dict 参数 |
| [adapter_protocol.py](adapter_protocol.py) | 01 的内部模块：IStrategy 协议、Engine 与 StrategyWrapper 适配器（不单独运行） |
| [dual_mode_adapter.py](dual_mode_adapter.py) | 02 的内部模块：IStrategy、双模式 StrategyWrapper 与 Engine（不单独运行） |
| [bar_context.py](bar_context.py) | 02 的内部模块：init+handlebar 模式使用的 BarContext 策略上下文（不单独运行） |
| [strategy_loader.py](strategy_loader.py) | 03 的内部模块：collect_strategy_functions 模式探测、call_handlebar 签名内省与模拟 Engine（不单独运行） |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
python 11_projects/01_ntrade_arch_demo/05_adapter/01_strategy_protocol.py
python 11_projects/01_ntrade_arch_demo/05_adapter/02_dual_mode.py
python 11_projects/01_ntrade_arch_demo/05_adapter/03_auto_detect.py
```

注意：本目录的引擎与策略均为纯 Python 模拟，不依赖真实 C++ 引擎。真实探测规则对照见 [03_auto_detect.py](03_auto_detect.py) 的 docstring。

表格中的内部模块仅被入口脚本导入，不单独运行。
