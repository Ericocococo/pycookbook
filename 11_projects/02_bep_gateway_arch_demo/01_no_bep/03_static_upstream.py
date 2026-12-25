"""静态 upstream 演示入口：多进程 worker + 写死的节点清单（模拟 nginx upstream）。

Python 3.11+，仅用标准库：python 03_static_upstream.py
演示：① 3 个子进程 worker + 静态 upstream，6 个请求按轮询均匀落到 W1/W2/W3；
② 杀掉 W2 后失败换节点重试，连续失败 max_fails=2 次摘除 fail_timeout=2s；
③ 新起 W4 但不在静态清单，它健康能响应却接不到流量；④ 节点增减要改配置并 reload。
相关文件：
- worker_service.py：每个 worker 子进程运行的 HTTP 服务；
- upstream.py：轮询、被动摘除、失败换节点重试与转发逻辑（内部模块，不单独运行）。
"""

import argparse
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

from upstream import (
    FAIL_TIMEOUT,
    MAX_FAILS,
    LocalServer,
    StaticUpstream,
    UpstreamHandler,
    get_json,
    pick_free_port,
    wait_ready,
)

UPSTREAM_NODES = ("W1", "W2", "W3")
WORKER_SCRIPT = Path(__file__).with_name("worker_service.py")


def start_worker(name, port):
    """启动一个 worker 子进程，输出丢弃避免混入演示输出。"""
    cmd = [sys.executable, str(WORKER_SCRIPT), "--port", str(port), "--name", name]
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
            procs[node.name] = start_worker(node.name, node.port)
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
        procs["W4"] = start_worker("W4", w4_port)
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
                                                 "子进程 worker 由 worker_service.py 启动。")
    # 调试时可固定参数：
    # args = parser.parse_args([])
    parser.parse_args()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
