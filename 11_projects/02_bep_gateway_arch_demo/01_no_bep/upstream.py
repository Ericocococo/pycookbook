"""静态 upstream 模拟（模拟 nginx upstream）：固定清单 + 轮询 + 被动摘除 + 失败换节点重试。

供 03_static_upstream.py 导入使用；本文件不是独立入口，不单独运行。
"""

import json
import os
import socket
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAX_FAILS = 2
FAIL_TIMEOUT = 2.0
FORWARD_TIMEOUT = 2.0
REQUEST_TIMEOUT = 5.0
# 绕开系统代理，避免本地请求被环境代理拦截
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def pick_free_port():
    """向系统要一个空闲的 127.0.0.1 端口。"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def get_json(url, timeout=REQUEST_TIMEOUT):
    """发 GET 并解析 JSON，返回 (状态码, dict)。"""
    with OPENER.open(url, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def wait_ready(url, timeout=5.0):
    """轮询 /api/status 直到 200，用于等待 worker 子进程就绪。"""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if get_json(url, timeout=1.0)[0] == 200:
                return True
        except OSError:
            time.sleep(0.05)
    return False


class JsonHandler(BaseHTTPRequestHandler):
    """公共 JSON 响应与静默访问日志。"""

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


class LocalServer(ThreadingHTTPServer):
    """本地演示服务：每连接一线程；Windows 不开启地址复用。"""

    # 请求线程设为守护线程：主程序退出时不等待请求线程收尾（ThreadingHTTPServer 默认已是 True）
    daemon_threads = True
    # os.name 在 Windows 上是 "nt"，Linux / macOS 上是 "posix":
    # Windows 不开启地址复用，避免两个进程静默绑定同一端口；POSIX 开启，重启更方便
    allow_reuse_address = os.name != "nt"


class StaticUpstream:
    """模拟 nginx upstream：固定清单 + 轮询 + 被动摘除 + 失败换节点重试。"""

    def __init__(self, nodes):
        self.nodes, self.cursor = nodes, 0

    def _pick(self, exclude, now):
        """从游标开始轮询，跳过本次已失败节点与摘除期内的节点。"""
        for step in range(len(self.nodes)):
            idx = (self.cursor + step) % len(self.nodes)
            node = self.nodes[idx]
            if node.name in exclude or node.fail_until > now:
                continue
            if node.fail_until:  # 摘除期已过：清零失败计数，放回轮询
                node.fails, node.fail_until = 0, 0.0
            self.cursor = (idx + 1) % len(self.nodes)
            return node
        return None

    def forward(self, path, query, no):
        """转发请求；连接失败换下一个节点重试，返回 (状态码, dict)。"""
        exclude = set()
        for _ in range(len(self.nodes)):
            node = self._pick(exclude, time.monotonic())
            if node is None:
                break
            exclude.add(node.name)
            url = f"http://127.0.0.1:{node.port}{path}" + (f"?{query}" if query else "")
            try:
                status, body = get_json(url, timeout=FORWARD_TIMEOUT)
            except OSError:
                node.fails += 1
                if node.fails >= MAX_FAILS:
                    node.fail_until = time.monotonic() + FAIL_TIMEOUT
                mark = f" → 摘除 {FAIL_TIMEOUT:.1f}s" if node.fails >= MAX_FAILS else ""
                print(f"[upstream] 请求#{no} {node.name} 连接失败，"
                      f"fails={node.fails}/{MAX_FAILS}{mark}")
                continue
            node.fails, node.fail_until = 0, 0.0
            if len(exclude) > 1:
                print(f"[upstream] 请求#{no} 重试选中 {node.name} → HTTP {status}")
            return status, body
        return 502, {"msg": "all upstream nodes failed"}


class UpstreamHandler(JsonHandler):
    """模拟 nginx：按静态清单把 /api/compute 转发给 worker。"""

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        if parsed.path == "/api/compute":
            self.server.seq += 1
            status, body = self.server.upstream.forward(parsed.path, parsed.query,
                                                        self.server.seq)
            self._send(status, body)
