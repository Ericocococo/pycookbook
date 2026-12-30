"""原生 http.server 最小示例：一个进程监听一个端口，返回 JSON。

Python 3.11+，仅用标准库：
    python 01_hello.py              # 自测：起服务 → GET /health → 打印 → 关闭
    python 01_hello.py --serve      # 前台常驻，默认 http://127.0.0.1:8000
    python 01_hello.py --serve --port 9000
    curl http://127.0.0.1:8000/health

只用 BaseHTTPRequestHandler 与 ThreadingHTTPServer，不依赖 Flask / FastAPI。
说明：http.server 适合教学、调试和基础用途，不直接用于生产。
"""

import argparse
import json
import os
import sys
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"
PORT = 8000
# urllib.request.ProxyHandler({})：创建代理处理器，空字典 {} 表示代理表为空、禁用系统/环境变量代理；
#   ProxyHandler() 不传参数时会读取 HTTP_PROXY / HTTPS_PROXY 等系统代理配置
# urllib.request.build_opener(...)：把这些处理器组装成可复用的 OpenerDirector 请求发送器
# 这样访问 127.0.0.1 本地地址时不会被公司/系统代理拦截，避免请求失败
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class Server(ThreadingHTTPServer):
    """ThreadingHTTPServer：每个请求一个线程。"""

    # 请求线程设为守护线程，主程序退出时不等待（ThreadingHTTPServer 默认已是 True）
    daemon_threads = True
    # os.name 在 Windows 上是 "nt"，Linux / macOS 上是 "posix"：
    # Windows 不开地址复用，避免两个进程静默绑定同一端口；其他系统开启以便重启
    allow_reuse_address = os.name != "nt"


class Handler(BaseHTTPRequestHandler):
    """请求处理器：按父类约定实现 do_GET，并重写 log_message 关闭访问日志。"""

    def do_GET(self):
        # self.path 由父类 BaseHTTPRequestHandler.parse_request() 解析请求行后写入
        if self.path != "/health":
            self.send_error(404, "Not Found")
            return
        body = json.dumps({"status": "ok"}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        """关闭默认访问日志：fmt 是 format 的缩写，指格式字符串；*args 是填充参数。"""


def run_serve(port):
    try:
        server = Server((HOST, port), Handler)
    except (OSError, OverflowError) as exc:
        print(f"[错误] 端口 {port} 无法监听：{exc}")
        return 1
    # server_address 是 (host, port) 元组，[1] 取实际监听端口；传 0 时由系统分配
    url = f"http://{HOST}:{server.server_address[1]}"
    print(f"[serve] 监听 {url}  Ctrl+C 退出", flush=True)
    try:
        # serve_forever 来自父类 socketserver.BaseServer：注册监听 socket → 循环等待新连接 →
        # 有连接就处理 → 直到 shutdown() 或 Ctrl+C；select 是 I/O 多路复用等待新连接，
        # poll_interval 是等待的最长秒数（默认 0.5）
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\n[serve] 收到 Ctrl+C，正在关闭...")
    finally:
        server.server_close()
        print("[serve] 已关闭")
    return 0


def run_demo():
    server = Server((HOST, 0), Handler)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05},
                              daemon=True)
    thread.start()
    url = f"http://{HOST}:{server.server_address[1]}/health"
    try:
        with _OPENER.open(url, timeout=5) as resp:
            print(f"GET {url} -> HTTP {resp.status} {resp.read().decode('utf-8')}")
        print("结论：BaseHTTPRequestHandler 解析请求，ThreadingHTTPServer 负责监听和开线程。")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
        print("已清理：服务已关闭")
    return 0


def main():
    # sys.stdout 是标准输出（正常结果），sys.stderr 是标准错误（错误/诊断）；
    # Windows 重定向到文件/管道时默认可能是 GBK，统一切 UTF-8 避免中文乱码或报错
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="原生 http.server 最小示例：GET /health 返回 JSON。")
    parser.add_argument("--serve", action="store_true", help="前台常驻服务（默认自测后退出）")
    parser.add_argument("--port", type=int, default=PORT,
                        help=f"--serve 时监听端口（默认 {PORT}；0 表示由系统分配）")
    # 调试时可固定参数（IDE 里取消下一行注释即可免输参数）：
    # args = parser.parse_args(["--serve", "--port", "8000"])
    args = parser.parse_args()
    print(f"[参数] {vars(args)}", flush=True)
    return run_serve(args.port) if args.serve else run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
