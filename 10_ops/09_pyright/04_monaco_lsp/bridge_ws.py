"""WebSocket 方案桥接处理 —— websockets 版

内部模块，不单独运行；由 02_lsp_bridge_ws.py 的 WebSocket 服务调用。
"""

import asyncio
import json

from langserver import start_pyright
from lsp_framing import _read_lsp_message, _write_lsp_message
from virtual_paths import _WORKSPACE_URI, _rewrite_to_real, _rewrite_to_virtual


# ──────────────────────────────────────────
# WebSocket 处理
# ──────────────────────────────────────────
async def lsp_handler(ws) -> None:
    """每个 WebSocket 连接启动一个 pyright 进程，双向桥接"""
    pyright = start_pyright()
    loop = asyncio.get_event_loop()

    async def ws_to_pyright():
        """前端 → Pyright（注入 rootUri，重写虚拟路径为真实路径）"""
        async for message in ws:
            text = message if isinstance(message, str) else message.decode()
            # 虚拟路径 → 磁盘真实路径
            text = _rewrite_to_real(text)
            # 拦截 initialize，注入 rootUri 让 Pyright 能找到 interface 包
            try:
                msg = json.loads(text)
                if msg.get("method") == "initialize":
                    msg.setdefault("params", {})
                    msg["params"]["rootUri"] = _WORKSPACE_URI
                    text = json.dumps(msg, ensure_ascii=False)
            except (json.JSONDecodeError, KeyError):
                pass
            _write_lsp_message(pyright.stdin, text.encode())

    async def pyright_to_ws():
        """Pyright → 前端（回写虚拟路径）"""
        while True:
            body = await loop.run_in_executor(
                None, _read_lsp_message, pyright.stdout
            )
            if body is None:
                break
            # 磁盘真实路径 → 虚拟路径
            text = _rewrite_to_virtual(body.decode())
            await ws.send(text)

    try:
        await asyncio.gather(ws_to_pyright(), pyright_to_ws())
    finally:
        pyright.kill()
