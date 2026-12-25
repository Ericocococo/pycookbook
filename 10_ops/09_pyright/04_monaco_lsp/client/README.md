# Monaco + Pyright 命令行测试客户端

[04_monaco_lsp](../README.md) 的独立命令行客户端，经 WebSocket 验证初始化、诊断、补全与悬浮文档；本目录脚本不被其他模块导入，需先启动上级桥接服务。

| 文件 | 作用 |
|------|------|
| [ws_client.py](ws_client.py) | 连接桥接服务发送 initialize/didOpen/completion/hover，打印诊断与结果（当前默认连 3002） |
| [lsp_client.py](lsp_client.py) | 内部模块，不单独运行：`LSPClient` 封装请求/通知/初始化/文档打开/补全/悬浮 |

## 运行

```bash
pip install websockets && npm install -g pyright

# 终端1：启动桥接（二选一）。ws_client.py 默认连 3002 FastAPI 方案
python 10_ops/09_pyright/04_monaco_lsp/03_lsp_bridge_fastapi.py --serve
# websockets 方案：改跑 02_lsp_bridge_ws.py --serve，并把 ws_client.py 的 ws_url 改为 ws://127.0.0.1:3001

# 终端2：运行客户端（使用虚拟 URI file:///workspace/main.py，由桥接层重写并解析 interface）
python 10_ops/09_pyright/04_monaco_lsp/client/ws_client.py
```
