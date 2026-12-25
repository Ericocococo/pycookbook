"""
Pyright LSP WebSocket 桥接服务 —— websockets 方案

优势：极简，只一个依赖，无路由/ASGI 转发层

职责：
  - WebSocket 接收前端 Monaco Editor 的 LSP 请求
  - 注入 rootUri，让 Pyright 能找到 interface 包提供补全
  - 转发给 pyright-langserver 子进程
  - 将 Pyright 响应回传给前端

前端同事连接：
  ws://127.0.0.1:3001

运行方式（在项目根目录）：
  python 10_ops/09_pyright/04_monaco_lsp/02_lsp_bridge_ws.py --serve

依赖：
  pip install websockets
  npm install -g pyright
"""

import argparse
import asyncio

import websockets

from bridge_ws import lsp_handler


# ──────────────────────────────────────────
# 启动
# ──────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pyright LSP WebSocket 桥接服务")
    parser.add_argument("--serve", action="store_true", help="启动服务")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3001)
    # args = parser.parse_args()
    args = parser.parse_args([
        "--serve",
    ])
    print(f"[参数] {vars(args)}", flush=True)

    if args.serve:
        async def _start():
            await websockets.serve(lsp_handler, args.host, args.port)
            print(f"WebSocket 服务:  ws://{args.host}:{args.port}")
            await asyncio.Future()  # 永久挂起

        asyncio.run(_start())
    else:
        print("Pyright LSP WebSocket 桥接服务（websockets 方案）")
        print()
        print("启动：python 02_lsp_bridge_ws.py --serve")
        print("前端连接：ws://127.0.0.1:3001")
