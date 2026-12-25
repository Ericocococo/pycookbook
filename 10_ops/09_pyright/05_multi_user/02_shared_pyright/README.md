# 阶段2：共享一个 Pyright

所有用户共享单个 Pyright 进程，通过 session ID、URI 文件名隔离、请求 ID 映射与出站路由区分用户，内存不随用户数增长。三种方案对比见 [05_multi_user/README.md](../README.md)，接口约定见 [API.md](../API.md)。

| 文件 | 作用 |
|------|------|
| [bridge.py](bridge.py) | FastAPI 桥接：共享 Pyright，会话/ID/URI 路由，ws://127.0.0.1:4002/lsp |
| [http_server.py](http_server.py) | Monaco 前端页面服务：http://127.0.0.1:9092 |
| [templates/index.html](templates/index.html) | Monaco Editor 前端页面（连接 4002） |
| [client/ws_client.py](client/ws_client.py) | 多用户并发测试客户端，默认端口 4002（见 [client/README.md](client/README.md)） |
| [interface/](interface/) | ntquant 接口声明包，供 Pyright 补全（见 [interface/README.md](interface/README.md)） |
| [virtual_paths.py](virtual_paths.py) | 内部模块，不单独运行：虚拟路径 ↔ 真实路径 / session 文件名映射 |
| [lsp_framing.py](lsp_framing.py) | 内部模块，不单独运行：LSP 消息读写 |
| [completion_ranking.py](completion_ranking.py) | 内部模块，不单独运行：补全排序（typing 符号与 dunder 排到末尾） |
| [pyright_manager.py](pyright_manager.py) | 内部模块，不单独运行：共享 Pyright 进程启动与初始化 |
| [message_router.py](message_router.py) | 内部模块，不单独运行：会话状态、请求 ID 映射与出站路由 |
| [bridge_server.py](bridge_server.py) | 内部模块，不单独运行：FastAPI `app` 与 `/lsp` 端点 |

## 运行

```bash
npm install -g pyright && pip install fastapi uvicorn websockets

python 10_ops/09_pyright/05_multi_user/02_shared_pyright/bridge.py --serve       # 终端1：桥接，常驻 4002
python 10_ops/09_pyright/05_multi_user/02_shared_pyright/http_server.py --serve  # 终端2：页面 9092
python 10_ops/09_pyright/05_multi_user/02_shared_pyright/client/ws_client.py --port 4002 --users 3  # 终端3：压测
```

浏览器打开 http://127.0.0.1:9092，退出按 Ctrl+C。注意：[bridge.py](bridge.py) 与 [http_server.py](http_server.py) 源码中 `parse_args(["--serve"])` 已固定预设，命令行追加 `--host`、`--port`、`--workers` 不会生效。
