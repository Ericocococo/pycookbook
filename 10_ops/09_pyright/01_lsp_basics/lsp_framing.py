"""LSP 消息帧读写工具 —— Content-Length 头 + JSON 体

内部模块，不单独运行；被 05~08 的演示脚本复用。
"""

import json


# ──────────────────────────────────────────
# LSP 消息工具
# ──────────────────────────────────────────
def read_message(p) -> dict | None:
    """读一条 LSP 消息：先读 Content-Length 头，再读对应字节数的 JSON 体"""
    content_length = 0
    while True:
        line = p.stdout.readline()  # bytes，如 b'Content-Length: 119\r\n'
        if not line:
            return None
        if line.startswith(b"Content-Length:"):
            content_length = int(line.split(b":")[1])
        if not line.strip():  # 空行 = 头部结束
            break
    return json.loads(p.stdout.read(content_length))


def send_message(p, data: dict) -> None:
    """发一条 LSP 消息：JSON 转 bytes，前面加 Content-Length 头（打印原始字节）"""
    body = json.dumps(data).encode()  # dict → JSON 字符串 → bytes
    cb = f"Content-Length: {len(body)}\r\n\r\n".encode() + body
    print(cb)
    p.stdin.write(cb)
    p.stdin.flush()


def read_lsp_message(stdout) -> bytes | None:
    """从 Pyright stdout 读取一条 LSP 消息（返回原始 JSON 字节体）"""
    content_length = 0
    while True:
        line = stdout.readline()
        if not line:
            return None
        if line.startswith(b"Content-Length:"):
            content_length = int(line.split(b":")[1])
        if not line.strip():
            break
    return stdout.read(content_length) if content_length > 0 else None


def write_lsp_message(stdin, raw: bytes) -> None:
    """向 Pyright stdin 写入一条 LSP 消息（补 Content-Length 头）"""
    stdin.write(f"Content-Length: {len(raw)}\r\n\r\n".encode() + raw)
    stdin.flush()


def make_lsp_message(data: dict) -> str:
    """把 dict 打包成 LSP 线格式字符串（Content-Length 头 + JSON 体）。

    bridge 的 ws_to_pyright 会 message.encode() 后写入管道，
    所以这里返回的 str encode 后必须是合法的 LSP 二进制帧。
    """
    body = json.dumps(data)
    return f"Content-Length: {len(body.encode())}\r\n\r\n{body}"
