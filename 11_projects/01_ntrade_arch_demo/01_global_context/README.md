# 01_global_context —— 全局上下文与模块级函数转发

ntrade 架构学习第 1 步：策略不传参，通过模块级函数转发到线程本地（`threading.local`）全局上下文，从而零改动切换回测与实盘。学习路线见[ntrade README](../README.md)。

| 文件 | 演示内容 |
|------|----------|
| [01_context_switch.py](01_context_switch.py) | 回测与实盘 provider 设置和清除、同一策略切换运行模式，以及多线程下 threading.local 隔离互不串扰 |
| [02_context_manager.py](02_context_manager.py) | 用 with 上下文管理器自动 set/clear、异常也能清理，退出 with 后调用抛 RuntimeError |
| [provider_context.py](provider_context.py) | 01 的内部模块：BacktestProvider 与 LiveProvider、threading.local 上下文、模块级转发函数、my_strategy 及多线程任务（不单独运行） |
| [managed_context.py](managed_context.py) | 02 的内部模块：threading.local 上下文、use_provider 上下文管理器、两种 Provider、模块级转发与 my_strategy（不单独运行） |

## 运行

仅用标准库，Python 3.12。在仓库根目录执行（Git Bash）：

```bash
python 11_projects/01_ntrade_arch_demo/01_global_context/01_context_switch.py
python 11_projects/01_ntrade_arch_demo/01_global_context/02_context_manager.py
```

注意：provider 与行情均为教学模拟，不连接真实数据源或交易接口。

表格中的内部模块仅被入口脚本导入，不单独运行。
