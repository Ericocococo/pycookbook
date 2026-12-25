"""
阶段2：共享一个 Pyright

所有用户共享一个 Pyright 进程，通过 session ID 区分用户。
桥接层负责三件事：URI 命名空间隔离、请求 ID 去重、出站路由。

用户隔离方式：用文件名区分，不建子目录
  用户A → file:///真实路径/_s_a1b2c3d4.py
  用户B → file:///真实路径/_s_c5d6e7f8.py

优点：内存高效（只需 ~150MB，不随用户数增长）
缺点：Pyright stdin/stdout 串行，用户多了会排队

运行方式（在项目根目录）：
  python 10_ops/09_pyright/05_multi_user/02_shared_pyright/bridge.py --serve

端口：ws://127.0.0.1:4002/lsp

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
    parser = argparse.ArgumentParser(description="阶段2：共享一个 Pyright")
    parser.add_argument("--serve", action="store_true", help="启动服务")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=4002)
    parser.add_argument("--workers", type=int, default=1, help="uvicorn worker 进程数（生产部署用）")
    args = parser.parse_args(["--serve"])
    print(f"[参数] {vars(args)}", flush=True)

    if args.serve:
        print(f"阶段2 桥接服务: ws://{args.host}:{args.port}/lsp")
        print(f"所有连接共享一个 Pyright 进程（uvicorn workers={args.workers}）")
        if args.workers > 1:
            uvicorn.run("bridge:app", host=args.host, port=args.port, workers=args.workers)
        else:
            uvicorn.run(app, host=args.host, port=args.port)
