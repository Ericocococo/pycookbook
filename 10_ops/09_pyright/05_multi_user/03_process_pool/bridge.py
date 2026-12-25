"""
阶段3：Pyright 进程池 + 调度

固定 N 个 Pyright Worker 进程，新连接按最少连接数分配到 Worker。
每个 Worker 内部的路由逻辑与阶段2相同（session ID + 文件名隔离 + ID 映射）。

用户隔离方式：用文件名区分，不建子目录
  用户A → file:///真实路径/_s_a1b2c3d4.py  (Worker-0)
  用户B → file:///真实路径/_s_c5d6e7f8.py  (Worker-1)

优点：兼顾内存和并发（N×150MB，N 可配置）
缺点：实现复杂，需要 Worker 生命周期管理

运行方式（在项目根目录）：
  python 10_ops/09_pyright/05_multi_user/03_process_pool/bridge.py --serve

端口：ws://127.0.0.1:4003/lsp

依赖：
  pip install fastapi uvicorn
  npm install -g pyright
"""

import argparse

import uvicorn

import bridge_server
from bridge_server import app


# ──────────────────────────────────────────
# 启动
# ──────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="阶段3：Pyright 进程池")
    parser.add_argument("--serve", action="store_true", help="启动服务")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=4003)
    parser.add_argument("--pool-size", type=int, default=3, help="Pyright Worker 数量")
    parser.add_argument("--workers", type=int, default=4, help="uvicorn worker 进程数（生产部署用）")
    args = parser.parse_args(["--serve"])
    print(f"[参数] {vars(args)}", flush=True)

    POOL_SIZE = args.pool_size
    bridge_server.POOL_SIZE = POOL_SIZE
    if args.serve:
        print(f"阶段3 桥接服务: ws://{args.host}:{args.port}/lsp")
        print(f"Pyright 进程池: {POOL_SIZE}，uvicorn workers: {args.workers}")
        if args.workers > 1:
            uvicorn.run("bridge:app", host=args.host, port=args.port, workers=args.workers)
        else:
            uvicorn.run(app, host=args.host, port=args.port)
