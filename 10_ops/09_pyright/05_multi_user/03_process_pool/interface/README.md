# 阶段3 ntquant 接口声明包

纯签名与文档的 ntquant 接口声明（无实现），供本阶段桥接启动的 Pyright Worker 解析 `from interface import ...` 补全与类型检查；每个阶段目录各带一份。上级见 [03_process_pool/README.md](../README.md)。不单独运行，由上级 [bridge.py](../bridge.py) 注入 `rootUri` 后交给 Pyright 静态分析。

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
python 10_ops/09_pyright/05_multi_user/03_process_pool/bridge.py --serve
```
