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
    """路由：/health、/api/status、/api/compute。

    log_message 重写父类方法；do_GET / do_POST 是按父类约定实现的请求处理方法
    （父类用 handle_one_request 按方法名动态查找，没有默认实现）；_send_json / _log_request /
    _log_body 是本类辅助方法。
    self.server 由父类绑定为当前 DemoServer 实例，served_count 保存在服务实例上。
    """

    def log_message(self, fmt, *args):
        """关闭默认访问日志：父类每处理一个请求会调用它；fmt 是 format 的缩写，指格式字符串，*args 是填充参数。"""

    def _log_request(self):
        """打印请求方法和完整 URL（含 Host 与路径；自定义辅助方法，不是重写父类）。"""
        # HTTP/1.1 请求通常带 Host 头（如 127.0.0.1:8081）；没有时用本机监听端口兜底
        host = self.headers.get("Host") or f"127.0.0.1:{self.server.server_address[1]}"
        print(f"[请求] {self.command} http://{host}{self.path}", flush=True)

    def _log_body(self, body):
        """打印 POST 请求体（自定义辅助方法，不是重写父类）。"""
        print(f"[请求体] {json.dumps(body, ensure_ascii=False)}", flush=True)

    def _send_json(self, status, payload):
        """把 payload（响应有效载荷，dict）序列化成 JSON 并写回响应。"""
        # ensure_ascii=False：中文等非 ASCII 字符原样输出，不转成 \uXXXX；默认 True 会转义
        # str 是文本，网络响应要写 bytes：encode("utf-8") 按 UTF-8 编码成字节串
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        # HTTP 响应顺序固定：状态行（send_response）→ 响应头（send_header）→ 空行（end_headers）→ 响应体（wfile.write）
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        # Content-Length 是响应体字节数（len(raw)），不是字符数
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _compute(self, info):
        # self.server 由父类 BaseHTTPRequestHandler.__init__ 绑定为当前 DemoServer 实例；
        # served_count 存在 DemoServer 上，所有请求线程共享同一个服务级计数器
        self.server.served_count += 1
        self._send_json(200, {"status": 0, "served_by": SERVED_BY, "pid": os.getpid(),
                              "served_count": self.server.served_count, "info": info})

    def do_GET(self):
        self._log_request()
        # self.path 由父类 BaseHTTPRequestHandler.parse_request() 解析请求行后写入实例，
        # 形如 "/api/status?x=1"（可能带查询串）；urlsplit(...).path 只取纯路径部分
        path = urllib.parse.urlsplit(self.path).path
        if path == "/health":
            self._send_json(200, {"status": "ok", "service": SERVICE_NAME, "pid": os.getpid()})
        elif path == "/api/status":
            data = {"served_by": SERVED_BY, "pid": os.getpid(),"served_count": self.server.served_count}
            self._send_json(200, {"status": 0, "data": data})
        elif path == "/api/compute":
            self._compute({"method": "GET"})
        else:
            self._send_json(404, {"status": -1, "msg": f"not found: {path}"})

    def do_POST(self):
        self._log_request()
        if urllib.parse.urlsplit(self.path).path != "/api/compute":
            self._send_json(404, {"status": -1, "msg": "not found"})
            return
        # self.headers 由父类 parse_request() 解析请求头后写入实例，是 HTTPMessage（类似字典）；
        # get("Content-Length") 拿请求体字节数，字段名大小写不敏感；没有该头时返回 None，用 or 0 兜底
        length = int(self.headers.get("Content-Length") or 0)
        # self.rfile 是父类 setup() 把客户端连接包装成的二进制输入流（'rb'）；
        # TCP 是字节流、没有消息边界，请求体没有“读完”标记，必须靠 Content-Length 知道读多少字节
        # read(length) 读取请求体的 length 个字节，再 decode + json.loads 解析成字典
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        self._log_body(body)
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
    # server_address 是 (host, port) 元组，[1] 取实际监听端口；--port 0 时由系统分配
    url = f"http://127.0.0.1:{server.server_address[1]}"
    print(f"[serve] 监听 {url}  pid={os.getpid()}，Ctrl+C 退出", flush=True)
    try:
        # serve_forever 来自父类 socketserver.BaseServer：注册监听 socket → 循环等待新连接 →
        # 有连接就调用请求处理流程 → 一直运行到 shutdown() 或 Ctrl+C；
        # select 是 I/O 多路复用等待：交给系统监听 socket 是否可读/有新连接；
        # 没有连接时最多等 poll_interval 秒（默认 0.5），有连接立即返回，不是请求处理间隔
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\n[serve] 收到 Ctrl+C，正在关闭...")
    finally:
        server.server_close()
        print("[serve] 已关闭")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
