"""
Pyright LSP WebSocket 桥接服务 —— FastAPI 方案

优势：可混合 HTTP + WebSocket 共用一个端口，有路由、中间件、自动文档

与 websockets 方案的区别：
  - FastAPI 底层用的还是 websockets 库，多了 ASGI 转发层（性能差异可忽略）
  - 多了路由能力（/lsp、/health 等可以写在不同函数）
  - 自带 /docs 交互式 API 文档
  - 启动方式不同：uvicorn.run(app) 而非 websockets.serve()

职责：
  - WebSocket 接收前端 Monaco Editor 的 LSP 请求
  - 注入 rootUri，让 Pyright 能找到 interface 包提供补全
  - 转发给 pyright-langserver 子进程
  - 将 Pyright 响应回传给前端

前端同事连接：
  ws://127.0.0.1:3002/lsp

运行方式（在项目根目录）：
  python 10_ops/09_pyright/04_monaco_lsp/03_lsp_bridge_fastapi.py --serve

依赖：
  pip install fastapi uvicorn
  npm install -g pyright
"""

import argparse

import uvicorn

from bridge_fastapi import app


# ──────────────────────────────────────────
# 启动
# ──────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pyright LSP WebSocket 桥接服务（FastAPI）")
    parser.add_argument("--serve", action="store_true", help="启动服务")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3002)
    # args = parser.parse_args()
    args = parser.parse_args([
        '--serve',
    ])
    print(f"[参数] {vars(args)}", flush=True)

    if args.serve:
        uvicorn.run(app, host=args.host, port=args.port)
    else:
        print("Pyright LSP WebSocket 桥接服务（FastAPI 方案）")
        print()
        print("启动：python 03_lsp_bridge_fastapi.py --serve")
        print("前端连接：ws://127.0.0.1:3002/lsp")
        print("健康检查：http://127.0.0.1:3002/health")
        print("API 文档：http://127.0.0.1:3002/docs")
