"""单进程服务的客户端：依次请求 /health、/api/compute、/api/status。

Python 3.11+，仅用标准库：
    终端 1：python 01_single_process.py
    终端 2：python 02_single_process_client.py
            python 02_single_process_client.py --port 9000

服务端默认监听 127.0.0.1:8081；客户端按同样的端口发 3 个请求并打印结果。
发送层有两个函数：request（urlopen，默认 opener）和 request_no_proxy（禁用代理）。
每个接口单独一个函数：get_health / post_compute / get_status，main() 只做编排。
"""

import argparse
import json
import sys
import urllib.error
import urllib.request

DEFAULT_PORT = 8081

# urllib.request.ProxyHandler({})：创建代理处理器，空字典 {} 表示代理表为空、禁用系统/环境变量代理；
#   ProxyHandler() 不传参数时会读取 HTTP_PROXY / HTTPS_PROXY 等系统代理配置
# urllib.request.build_opener(...)：把这些处理器组装成可复用的 OpenerDirector 请求发送器
# 这样访问 127.0.0.1 本地地址时不会被公司/系统代理拦截，避免请求失败
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _build_request(url, payload=None):
    """构造 Request：payload 为 None 时发 GET，否则转成 JSON 作为 POST 请求体。

    参数 payload 是英文“有效载荷”（不是缩写），这里指要发送的业务数据。
    """
    # 请求体要 bytes：JSON 字符串 encode("utf-8") 按 UTF-8 编码成字节串
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    return urllib.request.Request(url, data=data, method="POST" if data else "GET")


def request(url, payload=None, timeout=5.0):
    """方式一：用 urllib.request.urlopen 发送，走默认 opener（可能使用系统/环境代理）。

    这里演示不用 with 的写法：手动在 finally 中 close；实际开发推荐优先用 with。
    """
    req = _build_request(url, payload)
    resp = urllib.request.urlopen(req, timeout=timeout)
    try:
        return resp.status, json.loads(resp.read().decode("utf-8"))
    finally:
        # 不用 with 时必须自己关闭响应对象，避免异常时连接未释放
        resp.close()


def request_no_proxy(url, payload=None, timeout=5.0):
    """方式二：用自定义 _OPENER 发送，禁用系统/环境代理（本 demo 访问 127.0.0.1 用这个）。

    用 with 写法：退出代码块时自动调用 resp.close()，即使读取/解析抛异常也会关闭。
    """
    req = _build_request(url, payload)
    with _OPENER.open(req, timeout=timeout) as resp:
        # 响应体是 bytes：先 decode("utf-8") 变回 JSON 字符串，再 json.loads 解析成 dict
        return resp.status, json.loads(resp.read().decode("utf-8"))


def get_health(base):
    """① 请求 GET /health，打印服务健康状态。"""
    status, health = request_no_proxy(f"{base}/health")
    print(f"① GET  /health       HTTP {status} -> {health}")


def post_compute(base):
    """② 请求 POST /api/compute，提交一次计算并打印结果。"""
    # payload = 有效载荷（要提交的业务数据）；_build_request() 会把它序列化成 JSON 放进 POST 请求体
    payload = {"factor": "momentum_20d", "symbols": ["000001.SZ", "600000.SH"]}
    status, compute = request_no_proxy(f"{base}/api/compute", payload)
    print(f"② POST /api/compute  HTTP {status} -> served_by={compute['served_by']} "
          f"pid={compute['pid']} served_count={compute['served_count']}")


def get_status(base):
    """③ 请求 GET /api/status，打印服务端状态。"""
    status, resp = request_no_proxy(f"{base}/api/status")
    data = resp["data"]
    print(f"③ GET  /api/status   HTTP {status} -> served_by={data['served_by']} "
          f"pid={data['pid']} served_count={data['served_count']}")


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
        get_health(base)
        post_compute(base)
        get_status(base)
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
