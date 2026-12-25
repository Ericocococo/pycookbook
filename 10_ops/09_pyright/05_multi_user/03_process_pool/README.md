# 阶段3：进程池

固定 N 个 Pyright Worker 进程池，新连接按最少连接数调度到 Worker，兼顾内存与并发。三种方案对比见 [05_multi_user/README.md](../README.md)，接口约定见 [API.md](../API.md)。

| 文件 | 作用 |
|------|------|
| [bridge.py](bridge.py) | FastAPI 桥接：Pyright 进程池 + 最少连接调度，ws://127.0.0.1:4003/lsp，`GET /status` 查看负载 |
| [http_server.py](http_server.py) | Monaco 前端页面服务：http://127.0.0.1:9093 |
| [templates/index.html](templates/index.html) | Monaco Editor 前端页面（连接 4003） |
| [client/ws_client.py](client/ws_client.py) | 多用户并发测试客户端，默认端口 4003（见 [client/README.md](client/README.md)） |
| [interface/](interface/) | ntquant 接口声明包，供 Pyright 补全（见 [interface/README.md](interface/README.md)） |
| [virtual_paths.py](virtual_paths.py) | 内部模块，不单独运行：虚拟路径 ↔ 真实路径 / session 文件名映射 |
| [lsp_framing.py](lsp_framing.py) | 内部模块，不单独运行：LSP 消息读写 |
| [completion_ranking.py](completion_ranking.py) | 内部模块，不单独运行：补全排序（typing 符号与 dunder 排到末尾） |
| [langserver.py](langserver.py) | 内部模块，不单独运行：定位 `pyright-langserver` |
| [pyright_worker.py](pyright_worker.py) | 内部模块，不单独运行：单个 Worker 的 Pyright 进程、初始化与路由 |
| [bridge_server.py](bridge_server.py) | 内部模块，不单独运行：FastAPI `app`、`/status`、`/lsp` 与 Worker 池生命周期 |

## 运行

```bash
npm install -g pyright && pip install fastapi uvicorn websockets

python 10_ops/09_pyright/05_multi_user/03_process_pool/bridge.py --serve       # 终端1：桥接，常驻 4003
python 10_ops/09_pyright/05_multi_user/03_process_pool/http_server.py --serve  # 终端2：页面 9093
python 10_ops/09_pyright/05_multi_user/03_process_pool/client/ws_client.py --port 4003 --users 3  # 终端3：压测
curl http://127.0.0.1:4003/status  # 查看各 Worker 连接数
```

浏览器打开 http://127.0.0.1:9093，退出按 Ctrl+C。注意：[bridge.py](bridge.py) 实际以 `parse_args(["--serve"])` 固定预设运行（默认 3 个 Worker、1 个 uvicorn worker），命令行追加 `--pool-size`、`--workers`、`--port` 不会生效。
