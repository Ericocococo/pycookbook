# 03_mixin_assembly —— Mixin 多继承组装

ntrade 架构学习第 3 步：按数据维度把 provider 拆成 Mixin 小类再多继承组装，并演示 C++ 优先、Python 兜底的双路径模式。学习路线见[ntrade README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_mixin_basics.py](01_mixin_basics.py) | MarketMixin、CalendarMixin、SectorMixin 与 BaseProvider 多继承组装，查看 MRO 与 isinstance 检查 |
| [02_dual_path.py](02_dual_path.py) | C++ 引擎可用时走快速路径，引擎异常或为 None 时自动回退 Python 实现 |
| [provider_mixins.py](provider_mixins.py) | 01 的内部模块：BaseProvider、MarketMixin、CalendarMixin、SectorMixin 与多继承组装的 BacktestProvider（不单独运行） |
| [dual_path_provider.py](dual_path_provider.py) | 02 的内部模块：FastEngine、BaseProvider、双路径 CalendarMixin/SectorMixin 与引用 self._engine 的 BacktestProvider（不单独运行） |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
python 11_projects/01_ntrade_arch_demo/03_mixin_assembly/01_mixin_basics.py
python 11_projects/01_ntrade_arch_demo/03_mixin_assembly/02_dual_path.py
```

注意：[02_dual_path.py](02_dual_path.py) 中的 C++ 引擎为模拟对象，不依赖真实 C++ 扩展。

表格中的内部模块仅被入口脚本导入，不单独运行。
