"""LSP 消息读写 —— Content-Length 头 + JSON 体

内部模块，不单独运行；由 pyright_manager.py、message_router.py、bridge_server.py 调用。
"""


# ──────────────────────────────────────────
# LSP 消息读写
# ──────────────────────────────────────────
def _read_lsp_message(stdout) -> bytes | None:
    """从 pyright stdout 读取一条 LSP 消息"""
    content_length = 0
    while True:
        line = stdout.readline()
        if not line:
            return None
        line = line.strip()
        if not line:
            break
        if line.startswith(b"Content-Length:"):
            content_length = int(line.split(b":")[1].strip())
    if content_length == 0:
        return None
    return stdout.read(content_length)


def _write_lsp_message(stdin, raw: bytes) -> None:
    """向 pyright stdin 写入一条 LSP 消息"""
    header = f"Content-Length: {len(raw)}\r\n\r\n".encode()
    stdin.write(header + raw)
    stdin.flush()
