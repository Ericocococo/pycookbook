# LSP 同步版测试客户端

[03_lsp_server](../README.md) 同步版桥接配套的命令行测试脚本；本目录无服务端，配套桥接为 [02_lsp_bridge_sync.py](../02_lsp_bridge_sync.py)（ws://127.0.0.1:3001），`http_client.py` 访问的服务位于 [04_monaco_lsp](../../04_monaco_lsp/README.md)。

| 文件 | 作用 |
|------|------|
| [lsp_messages.py](lsp_messages.py) | LSP JSON-RPC 消息模板字典，直接运行可打印参考 |
| [lsp_request_templates.py](lsp_request_templates.py) | 内部模块，不单独运行：LSP 请求类消息模板字典 |
| [lsp_notification_templates.py](lsp_notification_templates.py) | 内部模块，不单独运行：LSP 通知类消息模板字典 |
| [lsp_enums.py](lsp_enums.py) | 内部模块，不单独运行：补全类型 kind 与诊断级别 severity 枚举参考 |
| [ws_client_sync.py](ws_client_sync.py) | 同步 WebSocket 客户端（websocket-client），测试初始化/补全/悬浮 |
| [http_client.py](http_client.py) | requests 客户端，检查 8080 页面与 3002 `/health`、`/docs` |

## 运行

```bash
pip install websockets websocket-client requests && npm install -g pyright
python 10_ops/09_pyright/03_lsp_server/client/lsp_messages.py  # 仅打印消息模板

# 同步客户端：终端1 启动桥接（常驻 3001），终端2 运行客户端
python 10_ops/09_pyright/03_lsp_server/02_lsp_bridge_sync.py --serve
python 10_ops/09_pyright/03_lsp_server/client/ws_client_sync.py

# HTTP 客户端：先启动 04_monaco_lsp 的页面与 FastAPI 服务
python 10_ops/09_pyright/04_monaco_lsp/01_http_server.py --serve
python 10_ops/09_pyright/04_monaco_lsp/03_lsp_bridge_fastapi.py --serve
python 10_ops/09_pyright/03_lsp_server/client/http_client.py
```
