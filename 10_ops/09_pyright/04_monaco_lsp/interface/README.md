# ntquant 交易 API 接口声明包

仅含签名与文档的 ntquant 接口声明（无实现）。由上级 [04_monaco_lsp/README.md](../README.md) 的桥接服务在 `initialize` 时注入 `rootUri` 指向本目录，Pyright 据此为 `from interface import ...` 提供补全与类型检查。不单独运行，不直接作为运行时代码导入。

| 模块 | 作用 |
|------|------|
| [__init__.py](__init__.py) | 导出常用数据类型与常量 |
| [nttype.py](nttype.py) | 交易对象：StockAccount、NtAsset、NtOrder、NtTrade、NtPosition 等 |
| [ntconstant.py](ntconstant.py) | 买卖方向、报价类型、市场、委托状态、账号状态常量 |
| [ntdata.py](ntdata.py) | 行情函数签名：get_market_data_ex、subscribe_quote、get_full_tick 等 |
| [nttrader.py](nttrader.py) | NtQuantTrader 类、回调与模块级下单/查询函数 |
| [ntcontext.py](ntcontext.py) | 策略上下文 Protocol：INTradeContext（init/handlebar） |
| [ntresult.py](ntresult.py) | 回测结果 TypedDict：BacktestResult |

## 使用方式

依赖 pyright（`npm install -g pyright`）。不单独运行；启动上级桥接后，在浏览器或客户端写 `from interface import ntdata` 等语句即可获得补全。

```bash
python 10_ops/09_pyright/04_monaco_lsp/02_lsp_bridge_ws.py --serve       # 方案一 ws://127.0.0.1:3001
python 10_ops/09_pyright/04_monaco_lsp/03_lsp_bridge_fastapi.py --serve  # 方案二 ws://127.0.0.1:3002/lsp
```
