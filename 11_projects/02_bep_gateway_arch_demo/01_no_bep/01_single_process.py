"""单进程单实例：一个进程监听一个端口，不需要 nginx / bep / be_center。

Python 3.11+，仅用标准库：
    python 01_single_process.py                  # 自测：起服务 → 3 个请求 → 清理
    python 01_single_process.py --serve          # 前台常驻（默认端口 8081）
    python 01_single_process.py --serve --port 9000

演示：GET /health、POST /api/compute、GET /api/status；打印 served_by / pid / served_count。
结论：单进程没有多实例选节点、服务发现、跨节点协调，不需要网关 / 注册中心；
Flask 的 flask run、FastAPI 的 uvicorn app:app 都是这个形态。
"""

import argparse
import json
import os
import sys
import threading
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVICE_NAME = "single-process-demo"
SERVED_BY = "single-process"
DEFAULT_PORT = 8081
TIMEOUT = 5.0


class DemoServer(ThreadingHTTPServer):
    """单进程服务：一个端口，多连接由线程处理（仅演示）。"""

    daemon_threads = True
    # Windows 上 SO_REUSEADDR 会让两个进程静默绑定同一端口，只在 POSIX 开启
    allow_reuse_address = os.name != "nt"

    def __init__(self, addr, handler):
        super().__init__(addr, handler)
        self.served_count = 0


class DemoHandler(BaseHTTPRequestHandler):
    """路由：/health、/api/status、/api/compute。"""

    def log_message(self, fmt, *args):
        """关闭默认访问日志，保持输出干净。"""

    def _send_json(self, status, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _compute(self, info):
        self.server.served_count += 1
        self._send_json(200, {"status": 0, "served_by": SERVED_BY, "pid": os.getpid(),
                              "served_count": self.server.served_count, "info": info})

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path == "/health":
            self._send_json(200, {"status": "ok", "service": SERVICE_NAME, "pid": os.getpid()})
        elif path == "/api/status":
            data = {"served_by": SERVED_BY, "pid": os.getpid(),
                    "served_count": self.server.served_count}
            self._send_json(200, {"status": 0, "data": data})
        elif path == "/api/compute":
            self._compute({"method": "GET"})
        else:
            self._send_json(404, {"status": -1, "msg": f"not found: {path}"})

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path != "/api/compute":
            self._send_json(404, {"status": -1, "msg": "not found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        self._compute({"method": "POST", "body": body})


def request(opener, url, payload=None):
    """发 GET，或带 JSON body 的 POST；返回 (状态码, JSON dict)。"""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    with opener.open(req, timeout=TIMEOUT) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def run_serve(port):
    try:
        server = DemoServer(("127.0.0.1", port), DemoHandler)
    except (OSError, OverflowError) as exc:
        print(f"[错误] 端口 {port} 无法监听：{exc}")
        return 1
    url = f"http://127.0.0.1:{server.server_address[1]}"
    print(f"[serve] 监听 {url}  pid={os.getpid()}，Ctrl+C 退出", flush=True)
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\n[serve] 收到 Ctrl+C，正在关闭...")
    finally:
        server.server_close()
        print("[serve] 已关闭")
    return 0


def run_demo():
    server = DemoServer(("127.0.0.1", 0), DemoHandler)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05},
                              daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        print(f"服务已启动：{base}  pid={os.getpid()}（自测时服务与客户端在同一进程）")
        status, health = request(opener, f"{base}/health")
        print(f"① GET  /health       HTTP {status} -> {health}")
        payload = {"factor": "momentum_20d", "symbols": ["000001.SZ", "600000.SH"]}
        status, compute = request(opener, f"{base}/api/compute", payload)
        print(f"② POST /api/compute  HTTP {status} -> served_by={compute['served_by']} "
              f"pid={compute['pid']} served_count={compute['served_count']}")
        status, resp = request(opener, f"{base}/api/status")
        data = resp["data"]
        print(f"③ GET  /api/status   HTTP {status} -> served_by={data['served_by']} "
              f"pid={data['pid']} served_count={data['served_count']}")
        print("结论：单进程单实例不需要 nginx / bep / be_center；"
              "Flask 的 flask run、FastAPI 的 uvicorn app:app 都是这个形态。")
        return 0
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
        print("已清理：服务线程已停止")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="单进程单实例 HTTP 服务演示：默认自测，--serve 前台常驻。")
    parser.add_argument("--serve", action="store_true", help="前台常驻运行服务（默认自测后退出）")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT,
                        help=f"--serve 时监听端口（默认 {DEFAULT_PORT}；0 表示由系统分配）")
    args = parser.parse_args()
    return run_serve(args.port) if args.serve else run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
