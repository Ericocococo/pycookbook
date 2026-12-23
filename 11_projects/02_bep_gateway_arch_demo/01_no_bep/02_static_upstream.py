"""静态 upstream 演示：多进程 worker + 写死的节点清单（模拟 nginx upstream）。

Python 3.11+，仅用标准库：python 02_static_upstream.py
演示：① 3 个子进程 worker + 静态 upstream，6 个请求按轮询均匀落到 W1/W2/W3；
② 杀掉 W2 后失败换节点重试，连续失败 max_fails=2 次摘除 fail_timeout=2s；
③ 新起 W4 但不在静态清单，它健康能响应却接不到流量；④ 节点增减要改配置并 reload。
对应真实项目：quant.core.frame 的 nginx 按路径转发到 Swarm 服务名（bep:8080 等），
节点选择与重试在 bep，注册与健康检查摘除在 be_center；本 demo 模拟"没有 bep、
直接用 nginx upstream 多台 Python 服务"的常规形态。
"""

import argparse
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

UPSTREAM_NODES = ("W1", "W2", "W3")
MAX_FAILS = 2
FAIL_TIMEOUT = 2.0
FORWARD_TIMEOUT = 2.0
REQUEST_TIMEOUT = 5.0
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # 绕开系统代理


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
        pass

    def _send(self, status, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


class LocalServer(ThreadingHTTPServer):
    """本地演示服务：每连接一线程；Windows 不开启地址复用。"""

    daemon_threads = True
    allow_reuse_address = os.name != "nt"


class WorkerHandler(JsonHandler):
    """worker 路由：/api/status、/api/compute。"""

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        server = self.server
        if path == "/api/status":
            self._send(200, {"worker": server.name, "served_count": server.served_count})
        elif path == "/api/compute":
            server.served_count += 1
            self._send(200, {"served_by": server.name, "pid": os.getpid()})


def run_worker(port, name):
    """子进程入口：起一个 worker HTTP 服务并常驻。"""
    server = LocalServer(("127.0.0.1", port), WorkerHandler)
    server.name, server.served_count = name, 0
    server.serve_forever(poll_interval=0.05)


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


def start_worker(script, name, port):
    """启动一个 worker 子进程，输出丢弃避免混入演示输出。"""
    cmd = [sys.executable, script, "--worker-port", str(port), "--worker-name", name]
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def stop_worker(proc):
    """结束子进程：先 terminate，等不到再 kill。"""
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


def call_compute(url):
    """发业务请求，返回 (HTTP 状态码, served_by)。"""
    status, data = get_json(url)
    return status, data["served_by"]


def run_demo():
    script = str(Path(__file__).resolve())
    nodes = [SimpleNamespace(name=n, port=pick_free_port(), fails=0, fail_until=0.0)
             for n in UPSTREAM_NODES]
    server = LocalServer(("127.0.0.1", 0), UpstreamHandler)
    server.upstream, server.seq = StaticUpstream(nodes), 0
    thread = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    procs = {}
    try:
        print("启动 3 个 worker 子进程 + 父进程静态 upstream（模拟 nginx upstream）")
        for node in nodes:
            procs[node.name] = start_worker(script, node.name, node.port)
            if not wait_ready(f"http://127.0.0.1:{node.port}/api/status"):
                print(f"[错误] worker {node.name} 未就绪")
                return 1
            print(f"  worker {node.name}: pid={procs[node.name].pid}  "
                  f"http://127.0.0.1:{node.port}")
        print(f"静态 upstream 监听 {base}；清单写死 {list(UPSTREAM_NODES)}；"
              f"round-robin, max_fails={MAX_FAILS}, fail_timeout={FAIL_TIMEOUT:.1f}s")

        # ① 6 个顺序请求：轮询分布
        print("\n① 6 个顺序请求：轮询分布")
        served_list = [call_compute(f"{base}/api/compute?i={i}")[1] for i in range(1, 7)]
        print("  分布：" + ", ".join(f"{name}={served_list.count(name)}"
                                    for name in UPSTREAM_NODES))

        # ② 杀掉 W2：失败换节点重试 + 摘除
        print("\n② 杀掉 W2 后连发 5 个请求：失败换节点重试，达 max_fails 后摘除")
        _, first = call_compute(f"{base}/api/compute?i=7")
        stop_worker(procs["W2"])
        print(f"  预热请求#7 → {first} 后终止 W2（pid={procs['W2'].pid}）")
        results = [call_compute(f"{base}/api/compute?i={i}") for i in range(8, 13)]
        after = [served for _, served in results]
        ok_count = sum(status == 200 for status, _ in results)
        w2 = next(node for node in nodes if node.name == "W2")
        print(f"  5 个请求 served_by={after}；HTTP 200={ok_count}/5；W2 fails={w2.fails}")

        # ③ 新起 W4 但不在静态清单
        print("\n③ 新起 W4 但不在静态清单：健康却接不到流量")
        w4_port = pick_free_port()
        w4_url = f"http://127.0.0.1:{w4_port}"
        procs["W4"] = start_worker(script, "W4", w4_port)
        if not wait_ready(f"{w4_url}/api/status"):
            print("[错误] worker W4 未就绪")
            return 1
        print(f"  W4 已启动：pid={procs['W4'].pid}  {w4_url}（/api/status 正常，但清单没有 W4）")
        w4_list = [call_compute(f"{base}/api/compute?i={i}")[1] for i in range(13, 17)]
        w4_count = get_json(f"{w4_url}/api/status")[1]["served_count"]
        print(f"  4 个请求 served_by={w4_list}；直接查 W4：served_count={w4_count}")

        print("\n结论：静态 upstream 解决多机入口、轮询、被动摘除，但清单写死，"
              "W4 接不到流量；节点动态上下线需要注册中心（02_registry）。")
        return 0
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
        for proc in procs.values():
            stop_worker(proc)
        alive = [name for name, proc in procs.items() if proc.poll() is None]
        print(f"已清理：upstream 已关闭；子进程 {list(procs)} 全部退出={not alive}")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="静态 upstream 演示：父进程模拟 nginx，"
                                                 "子进程模拟 worker。")
    parser.add_argument("--worker-port", type=int, default=None, help="worker 端口（内部使用）")
    parser.add_argument("--worker-name", default="W?", help="worker 名称（内部使用）")
    args = parser.parse_args()
    if args.worker_port is not None:
        return run_worker(args.worker_port, args.worker_name)
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
