"""
阶段1：一连接一进程

每个 WebSocket 连接启动独立的 Pyright 进程，天然隔离，无需路由。

优点：简单，用户之间完全隔离
缺点：内存开销大（每进程 ~150MB），50 用户就要 ~7.5GB

架构：
  用户A ─→ ws_a ─→ Pyright_A
  用户B ─→ ws_b ─→ Pyright_B
  用户C ─→ ws_c ─→ Pyright_C

运行方式（在项目根目录）：
  python 10_ops/09_pyright/05_multi_user/01_per_process/bridge.py --serve

端口：ws://127.0.0.1:4001/lsp

依赖：
  pip install fastapi uvicorn
  npm install -g pyright
"""

import argparse

import uvicorn

from bridge_server import app


# ──────────────────────────────────────────
# 启动
# ──────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="阶段1：一连接一进程")
    parser.add_argument("--serve", action="store_true", help="启动服务")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=4001)
    parser.add_argument("--workers", type=int, default=1, help="uvicorn worker 进程数（生产部署用）")
    args = parser.parse_args(["--serve"])
    print(f"[参数] {vars(args)}", flush=True)

    if args.serve:
        print(f"阶段1 桥接服务: ws://{args.host}:{args.port}/lsp")
        print(f"每个连接独立启动一个 Pyright 进程（uvicorn workers={args.workers}）")
        if args.workers > 1:
            # 多 worker 模式需要用模块字符串，不能传 app 对象
            uvicorn.run("bridge:app", host=args.host, port=args.port, workers=args.workers)
        else:
            uvicorn.run(app, host=args.host, port=args.port)
