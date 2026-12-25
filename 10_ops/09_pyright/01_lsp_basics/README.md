# LSP 协议基础 —— 从子进程管道到 WebSocket 桥接

用 8 步练习掌握 LSP（Language Server Protocol）：启动 Pyright、收发消息、初始化、补全与桥接。总览见 [09_pyright/README.md](../README.md)。

| 文件 | 作用 |
|------|------|
| [01_popen_start.py](01_popen_start.py) | 用 subprocess.Popen 启动/等待子进程 |
| [02_pipe.py](02_pipe.py) | stdin/stdout 管道读写与双向对话 |
| [03_pyright_start.py](03_pyright_start.py) | 启动 pyright-langserver 并读首条消息 |
| [04_lsp_message.py](04_lsp_message.py) | Content-Length 头 + JSON 体消息格式与收发 |
| [05_lsp_init.py](05_lsp_init.py) | initialize → initialized → didOpen 握手 |
| [06_lsp_completion.py](06_lsp_completion.py) | 初始化后请求代码补全 |
| [07_01_websocket_server.py](07_01_websocket_server.py) / [07_02_websocket_client.py](07_02_websocket_client.py) | WebSocket 回声服务端/客户端（默认 3001） |
| [08_01_bridge.py](08_01_bridge.py) / [08_02_bridge_client.py](08_02_bridge_client.py) | WS ↔ Pyright 桥接服务 / 测试客户端（注入自定义补全） |
| [lsp_framing.py](lsp_framing.py) | 内部模块，不单独运行：LSP 消息读写（Content-Length 头 + JSON 体）与 WebSocket 帧打包 |
| [lsp_message_fixtures.py](lsp_message_fixtures.py) | 内部模块，不单独运行：04/05 的请求、响应与诊断推送硬编码示例 |
| [completion_fixtures.py](completion_fixtures.py) | 内部模块，不单独运行：06 的诊断推送、补全响应节选与完整补全响应数据 |
| [custom_completions.py](custom_completions.py) | 内部模块，不单独运行：08 桥接注入的自定义补全项 |
| [response_fixtures.py](response_fixtures.py) | 内部模块，不单独运行：08 桥接的补全与诊断响应示例数据 |
| [bridge_server.py](bridge_server.py) | 内部模块，不单独运行：08_01 的 WebSocket ↔ Pyright 双向转发与补全注入 |
| [bridge_client.py](bridge_client.py) | 内部模块，不单独运行：08_02 的 LSP 请求流程与响应等待 |

## 运行

```bash
npm install -g pyright && pip install websockets  # 03~06、08 需 pyright；07、08 需 websockets
python 01_popen_start.py && python 02_pipe.py && python 03_pyright_start.py
python 04_lsp_message.py && python 05_lsp_init.py && python 06_lsp_completion.py
python 07_01_websocket_server.py --serve   # 终端 1 常驻 ws://127.0.0.1:3001，Ctrl+C 停止
python 07_02_websocket_client.py --client  # 终端 2
python 08_01_bridge.py --serve             # 终端 1 常驻 ws://127.0.0.1:3001
python 08_02_bridge_client.py --client     # 终端 2：验证诊断与补全注入
```
