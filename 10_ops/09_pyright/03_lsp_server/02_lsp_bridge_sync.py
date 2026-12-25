"""
Pyright LSP WebSocket 桥接服务 —— websockets 同步版

对比异步版 (02_lsp_bridge_ws.py):
  - 不需要 asyncio / async / await
  - 用 threading 替代 asyncio.gather 实现双向读写
  - 启动: websockets.sync.server.serve() 替代 websockets.serve()

运行方式（在项目根目录）：
  python 10_ops/09_pyright/04_monaco_lsp/02_lsp_bridge_sync.py --serve

前端同事连接：
  ws://127.0.0.1:3001

依赖：
  pip install websockets
  npm install -g pyright
"""

import argparse

from websockets.sync.server import serve

from bridge_server import lsp_handler


# ──────────────────────────────────────────
# 启动
# ──────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pyright LSP WebSocket 桥接服务（同步版）")
    parser.add_argument("--serve", action="store_true", help="启动服务")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3001)
    args = parser.parse_args()
    print(f"[参数] {vars(args)}", flush=True)

    if args.serve:
        print(f"WebSocket 服务（同步版）:  ws://{args.host}:{args.port}")
        with serve(lsp_handler, args.host, args.port) as server:
            server.serve_forever()
    else:
        print("Pyright LSP WebSocket 桥接服务（websockets 同步版）")
        print()
        print("启动：python 02_lsp_bridge_sync.py --serve")
        print("前端连接：ws://127.0.0.1:3001")
