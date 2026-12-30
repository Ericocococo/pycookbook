"""静态 upstream 演示用的最小 worker 服务（模拟一个后端 bes 节点）。

Python 3.11+，仅用标准库：
    python worker_service.py --port 9001 --name W1   # 前台常驻，Ctrl+C 退出

通常由 03_static_upstream.py 以子进程方式启动，不需要手动运行。
接口：GET /api/status、GET /api/compute。
"""

import argparse
import json
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class WorkerServer(ThreadingHTTPServer):
    """worker 服务：一个进程监听一个端口，记录处理次数。"""

    # 请求线程设为守护线程：主程序退出时不等待请求线程收尾（ThreadingHTTPServer 默认已是 True）
    daemon_threads = True
    # os.name 在 Windows 上是 "nt"，Linux / macOS 上是 "posix":
    # Windows 不开启地址复用，避免两个进程静默绑定同一端口；POSIX 开启，重启更方便
    allow_reuse_address = os.name != "nt"

    def __init__(self, addr, handler, name):
        super().__init__(addr, handler)
        self.name = name
        # 该 worker 累计处理的 /api/compute 请求数（内存态，重启后清零）
        self.served_count = 0


class WorkerHandler(BaseHTTPRequestHandler):
    """worker 路由：/api/status、/api/compute。"""

    def log_message(self, fmt, *args):
        """关闭默认访问日志：父类每处理一个请求会调用它；fmt 是 format 的缩写，指格式字符串，*args 是填充参数。"""

    def _send(self, status, payload):
        # ensure_ascii=False：中文等非 ASCII 字符原样输出，不转成 \uXXXX
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        server = self.server
        if path == "/api/status":
            self._send(200, {"worker": server.name, "served_count": server.served_count})
        elif path == "/api/compute":
            server.served_count += 1
            self._send(200, {"served_by": server.name, "pid": os.getpid()})
        else:
            self._send(404, {"status": -1, "msg": f"not found: {path}"})


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="静态 upstream 演示用的 worker 服务：提供 /api/status 与 /api/compute。")
    parser.add_argument("--port", type=int, default=9001,
                        help="监听端口（默认 9001；0 表示由系统分配）")
    parser.add_argument("--name", default="W1", help="worker 名称（默认 W1）")
    # 调试时可固定参数（IDE 里取消下一行注释即可免输参数）：
    # args = parser.parse_args(["--port", "9001", "--name", "W1"])
    args = parser.parse_args()
    # vars(args)：把 Namespace 转成字典方便打印；flush=True：立即刷新输出
    print(f"[参数] {vars(args)}", flush=True)

    try:
        server = WorkerServer(("127.0.0.1", args.port), WorkerHandler, args.name)
    except (OSError, OverflowError) as exc:
        print(f"[错误] worker {args.name} 端口 {args.port} 无法监听：{exc}")
        return 1
    url = f"http://127.0.0.1:{server.server_address[1]}"
    print(f"[worker] {args.name} 监听 {url}  pid={os.getpid()}，Ctrl+C 退出", flush=True)
    try:
        server.serve_forever(poll_interval=0.05)
    except KeyboardInterrupt:
        print(f"\n[worker] {args.name} 收到 Ctrl+C，正在关闭...")
    finally:
        server.server_close()
        print(f"[worker] {args.name} 已关闭")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
