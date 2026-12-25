"""单进程服务的客户端：依次请求 /health、/api/compute、/api/status。

Python 3.11+，仅用标准库：
    终端 1：python 01_single_process.py
    终端 2：python 02_single_process_client.py
            python 02_single_process_client.py --port 9000

服务端默认监听 127.0.0.1:8081；客户端按同样的端口发 3 个请求并打印结果。
"""

import argparse
import json
import sys
import urllib.error
import urllib.request

DEFAULT_PORT = 8081

# 绕开系统代理，避免本地 127.0.0.1 请求被环境代理拦截
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def request(url, payload=None, timeout=5.0):
    """发 GET，或带 JSON body 的 POST；返回 (状态码, JSON dict)。"""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    with _OPENER.open(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="单进程服务客户端：依次请求 /health、/api/compute、/api/status。")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT,
                        help=f"服务端端口（默认 {DEFAULT_PORT}）")
    # 调试时可固定参数（IDE 里取消下一行注释即可免输参数）：
    # args = parser.parse_args(["--port", "8081"])
    args = parser.parse_args()
    # vars(args)：把 Namespace 转成字典方便打印；flush=True：立即刷新输出，不等缓冲区满
    print(f"[参数] {vars(args)}", flush=True)
    base = f"http://127.0.0.1:{args.port}"

    try:
        status, health = request(f"{base}/health")
        print(f"① GET  /health       HTTP {status} -> {health}")
        payload = {"factor": "momentum_20d", "symbols": ["000001.SZ", "600000.SH"]}
        status, compute = request(f"{base}/api/compute", payload)
        print(f"② POST /api/compute  HTTP {status} -> served_by={compute['served_by']} "
              f"pid={compute['pid']} served_count={compute['served_count']}")
        status, resp = request(f"{base}/api/status")
        data = resp["data"]
        print(f"③ GET  /api/status   HTTP {status} -> served_by={data['served_by']} "
              f"pid={data['pid']} served_count={data['served_count']}")
    except (OSError, urllib.error.URLError, ValueError, KeyError) as exc:
        print(f"[错误] 请求 {base} 失败：{exc}")
        print("       请先在另一个终端启动：python 01_single_process.py"
              + (f" --port {args.port}" if args.port != DEFAULT_PORT else ""))
        return 1

    print("结论：单进程单实例不需要 nginx / bep / be_center；"
          "Flask 的 flask run、FastAPI 的 uvicorn app:app 都是这个形态。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
