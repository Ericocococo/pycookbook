# 阶段2 多用户测试客户端

[02_shared_pyright](../README.md) 的并发测试脚本：模拟多个用户同时连接，用不同代码验证共享 Pyright 下的诊断与补全路由互不干扰。本目录脚本不被其他模块导入，需先启动上级 [bridge.py](../bridge.py)（ws://127.0.0.1:4002/lsp）。

| 文件 | 作用 |
|------|------|
| [ws_client.py](ws_client.py) | 并发连接并走 initialize/didOpen/诊断/补全，`--port`、`--users` 可调 |

## 运行

```bash
pip install websockets && npm install -g pyright

# 终端1：启动上级桥接（常驻，Ctrl+C 停止）
python 10_ops/09_pyright/05_multi_user/02_shared_pyright/bridge.py --serve

# 终端2：并发测试（默认端口 4002、3 个用户）
python 10_ops/09_pyright/05_multi_user/02_shared_pyright/client/ws_client.py --port 4002 --users 3
```

`--port` 也可指向 4001/4003，但需对应阶段桥接已启动。
