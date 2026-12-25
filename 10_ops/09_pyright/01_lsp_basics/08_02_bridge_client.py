"""⑧ 桥接客户端 —— 通过 WebSocket 连 bridge，测试完整链路

运行（先起 bridge，再跑本文件）：
  终端1  python 08_01_bridge.py --serve
  终端2  python 08_02_bridge_client.py --client

验证完整链路：客户端 ←WebSocket→ bridge ←管道→ Pyright
  ① initialize + initialized   握手
  ② didOpen                    打开文件，触发 Pyright 分析
  ③ 等 publishDiagnostics      接收诊断推送
  ④ textDocument/completion    请求补全，验证 bridge 注入的自定义项

为什么 recv 要在独立线程：
  Pyright 会主动推消息（诊断、日志），不跟你的请求一一对应。
  如果在主线程同步 recv，发完 didOpen 后你不知道下一条是日志还是诊断，
  只能一直阻塞等。recv 线程把所有消息扔进 queue，主线程按条件取。

数据流（注意两端格式不同）：
  发送：客户端 → WebSocket → bridge → Pyright stdin
        必须带 Content-Length 头（bridge 原样转发 bytes 给管道）
  接收：Pyright stdout → bridge → WebSocket → 客户端
        纯 JSON 字符串（bridge 已剥离 Content-Length 头）
"""

import argparse

from bridge_client import run_client


# ──────────────────────────────────────────
# 启动
# ──────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--client", action="store_true", help="起客户端")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3001)
    args = parser.parse_args(['--client'])
    print(f"[参数] {vars(args)}", flush=True)

    if args.client:
        try:
            run_client(args.host, args.port)
        except ConnectionRefusedError:
            print("连接被拒绝，请先启动 bridge: python 08_01_bridge.py --serve")
    else:
        print("bridge 客户端")
        print()
        print("先起 bridge: python 08_01_bridge.py --serve")
        print("再跑客户端: python 08_02_bridge_client.py --client")
