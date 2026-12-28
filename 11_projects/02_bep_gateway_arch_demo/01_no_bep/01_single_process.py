"""单进程服务端：一个进程监听一个端口，不需要 nginx / bep / be_center。

Python 3.11+，仅用标准库：
    python 01_single_process.py              # 监听 127.0.0.1:8081，Ctrl+C 退出
    python 01_single_process.py --port 9000  # 指定端口
    python 01_single_process.py --port 0     # 由系统分配端口（启动日志打印实际地址）

接口：GET /health、GET/POST /api/compute、GET /api/status。
客户端见同目录 02_single_process_client.py（另开一个终端运行）。
结论：单进程没有多实例选节点、服务发现、跨节点协调，不需要网关 / 注册中心。
"""

import argparse
import json
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVICE_NAME = "single-process-demo"
SERVED_BY = "single-process"
DEFAULT_PORT = 8081


class DemoServer(ThreadingHTTPServer):
    """单进程服务：一个端口，多连接由线程处理（仅演示）。"""

    # 请求线程设为守护线程：主程序退出时不等待请求线程收尾
    # （ThreadingHTTPServer 默认已是 True，这里显式写出）
    daemon_threads = True
    # os.name 在 Windows 上是 "nt"，Linux / macOS 上是 "posix":
    # Windows 不开启地址复用，避免两个进程静默绑定同一端口；POSIX 开启，Ctrl+C 后可立即重启
    allow_reuse_address = os.name != "nt"

    def __init__(self, addr, handler):
        super().__init__(addr, handler)
        # 当前服务实例累计处理的 /api/compute 请求数（内存态，重启后清零）
        self.served_count = 0


class DemoHandler(BaseHTTPRequestHandler):
    """路由：/health、/api/status、/api/compute。"""

    def log_message(self, fmt, *args):
        """关闭默认访问日志：父类每处理一个请求会调用它，fmt 是格式字符串，*args 是填充参数。"""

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


def main():
    # sys.stdout 是标准输出（正常结果），sys.stderr 是标准错误（错误/诊断）；
    # Windows 重定向到文件/管道时默认可能是 GBK，统一切 UTF-8 避免中文乱码或报错
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="单进程服务演示：一个进程监听一个端口，客户端用 02_single_process_client.py。")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT,
                        help=f"监听端口（默认 {DEFAULT_PORT}；0 表示由系统分配）")
    # 调试时可固定参数（IDE 里取消下一行注释即可免输参数）：
    # args = parser.parse_args(["--port", "8081"])
    args = parser.parse_args()
    # vars(args)：把 Namespace 转成字典方便打印；flush=True：立即刷新输出，不等缓冲区满
    print(f"[参数] {vars(args)}", flush=True)

    try:
        server = DemoServer(("127.0.0.1", args.port), DemoHandler)
    except (OSError, OverflowError) as exc:
        print(f"[错误] 端口 {args.port} 无法监听：{exc}")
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


if __name__ == "__main__":
    raise SystemExit(main())
