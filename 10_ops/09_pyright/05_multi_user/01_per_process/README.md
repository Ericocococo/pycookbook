# 阶段1：一连接一进程

每个 WebSocket 连接启动独立 Pyright 进程，用户完全隔离、无需路由，代价是内存随用户数线性增长。三种方案对比见 [05_multi_user/README.md](../README.md)。

| 文件 | 作用 |
|------|------|
| [bridge.py](bridge.py) | FastAPI 桥接：每连接独立 Pyright，ws://127.0.0.1:4001/lsp |
| [http_server.py](http_server.py) | Monaco 前端页面服务：http://127.0.0.1:9091 |
| [templates/index.html](templates/index.html) | Monaco Editor 前端页面（连接 4001） |
| [client/ws_client.py](client/ws_client.py) | 多用户并发测试客户端，默认端口 4001（见 [client/README.md](client/README.md)） |
| [interface/](interface/) | ntquant 接口声明包，供 Pyright 补全（见 [interface/README.md](interface/README.md)） |
| [virtual_paths.py](virtual_paths.py) | 内部模块，不单独运行：虚拟路径 ↔ 磁盘真实路径重写 |
| [lsp_framing.py](lsp_framing.py) | 内部模块，不单独运行：LSP 消息读写 |
| [completion_ranking.py](completion_ranking.py) | 内部模块，不单独运行：补全排序（typing 符号与 dunder 排到末尾） |
| [bridge_server.py](bridge_server.py) | 内部模块，不单独运行：FastAPI `app` 与 `/lsp` 端点 |

## 运行

```bash
npm install -g pyright && pip install fastapi uvicorn websockets

python 10_ops/09_pyright/05_multi_user/01_per_process/bridge.py --serve       # 终端1：桥接，常驻 4001
python 10_ops/09_pyright/05_multi_user/01_per_process/http_server.py --serve  # 终端2：页面 9091
python 10_ops/09_pyright/05_multi_user/01_per_process/client/ws_client.py --port 4001 --users 3  # 终端3：压测
```

浏览器打开 http://127.0.0.1:9091，退出按 Ctrl+C。注意：[bridge.py](bridge.py) 与 [http_server.py](http_server.py) 源码中 `parse_args(["--serve"])` 已固定预设，命令行追加 `--host`、`--port`、`--workers` 不会生效。
