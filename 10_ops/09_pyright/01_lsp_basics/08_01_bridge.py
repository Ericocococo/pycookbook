"""⑧ 串起来 —— 浏览器 ←WebSocket→ Python ←管道→ Pyright

运行（开两个终端）：
  终端1  python 08_01_bridge.py --serve
  终端2  python 08_02_bridge_client.py --client

把前面 7 步学到的全部拼在一起：
  ①③ subprocess.Popen 启动 Pyright
  ④⑤ 读写 LSP 消息、初始化
  ⑥ 请求补全、接收诊断
  ⑦ 用 WebSocket 接收前端请求
  ★ 注入自定义补全函数

前端连接: ws://127.0.0.1:3001
"""

import argparse

from websockets.sync.server import serve

from bridge_server import handle


# ──────────────────────────────────────────
# 启动
# ──────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3001)
    # args = parser.parse_args()
    args = parser.parse_args([
        '--serve',
    ])
    print(f"[参数] {vars(args)}", flush=True)

    if args.serve:
        print(f"LSP 桥接:  ws://{args.host}:{args.port}")
        with serve(handle, args.host, args.port) as server:
            server.serve_forever()
    else:
        print("LSP 桥接服务")
        print()
        print("启动: python 08_01_bridge.py --serve")
        print("客户端: python 08_02_bridge_client.py --client")
