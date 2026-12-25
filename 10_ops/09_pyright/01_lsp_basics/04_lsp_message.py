"""④ 看懂 LSP 消息格式 —— Content-Length 头 + JSON 体

运行: python 04_lsp_message.py

Pyright 通过 stdin/stdout 通信，消息格式固定：
  1. 先发一行 Content-Length: <字节数>\r\n
  2. 空一行 \r\n
  3. 发 JSON 体（正好 Content-Length 个字节）

关于分隔符 \r\n\r\n：
  - \r = 回车 (CR)，\n = 换行 (LF)，\r\n = CRLF
  - LSP 协议规定用 \r\n\r\n（和 HTTP 一样），跟操作系统无关
  - 哪怕在 Linux/Mac 上跑，也照样用 \r\n，不是 Windows 专属
  - 本文件用 \n\n 也能跑通只因 Pyright 解析宽容，规范写法是 \r\n\r\n

演示：
  ① 手动构造一条 LSP 消息
  ② 完整收发一轮（发请求 → 读响应）
"""

import json
import shutil
import subprocess


def demo01_format():
    """① LSP 消息的格式"""
    print("① LSP 消息格式")

    body = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {"processId": None, "capabilities": {}, "rootUri": None},
    })
    raw = body
    header = f"Content-Length: {len(raw)}\r\n\r\n"

    print(f"  完整消息:")
    print(f"  {(header + raw)!r}")
    print()
    print(f"  结构:")
    print(f"    Content-Length: {len(raw)}              ← 必须等于 JSON 字节数")
    print(f"    <空行>")
    print(f"    {body}                           ← JSON 体")


def demo02_roundtrip():
    """② 发一条消息，读一条响应"""
    print("\n② 发 initialize，收响应")

    exe = shutil.which("pyright-langserver")
    p = subprocess.Popen(
        [exe, "--stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        # 不加 text=True —— 跟 Pyright 通信一律用 bytes（Windows text 模式会把
        # \r\n 写成畸形的 \r\r\n，导致 Pyright 认不出消息边界卡死）
    )

    # 步骤 1：构造并发送 initialize 请求（bytes）
    body = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {"processId": None, "capabilities": {}, "rootUri": None},
    }).encode()
    p.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode() + body)
    p.stdin.flush()
    print("  已发送 initialize 请求")

    # 步骤 2：跳过 Pyright 的启动日志，等 initialize 响应
    while True:
        content_length = 0
        while True:
            line = p.stdout.readline()
            if line.startswith(b"Content-Length:"):
                content_length = int(line.split(b":")[1])
            if not line.strip():
                break

        body = p.stdout.read(content_length)
        data = json.loads(body)
        # 启动日志 → 跳过
        if data.get("method") == "window/logMessage":
            print(f"  Pyright 日志: {data['params']['message'][:50]}...")
            continue

        # initialize 响应
        if "id" in data and data["id"] == 1:
            caps = data["result"]["capabilities"]
            print(f"  响应 id={data['id']}，能力: {json.dumps(caps, ensure_ascii=False)[:100]}...")
            break

    p.kill()
    p.wait()


if __name__ == "__main__":
    demo01_format()
    demo02_roundtrip()
