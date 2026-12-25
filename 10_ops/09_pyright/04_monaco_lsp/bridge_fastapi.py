"""FastAPI 方案桥接服务 —— app、HTTP 端点与 WebSocket 桥接

内部模块，不单独运行；由 03_lsp_bridge_fastapi.py 启动。
"""

import asyncio
import json

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from langserver import _LANGSERVER, start_pyright
from lsp_framing import _read_lsp_message, _write_lsp_message
from virtual_paths import _WORKSPACE_URI, _rewrite_to_real, _rewrite_to_virtual

app = FastAPI(title="Pyright LSP Bridge")


# ──────────────────────────────────────────
# HTTP 端点（FastAPI 独有能力）
# ──────────────────────────────────────────
@app.get("/health")
async def health():
    """健康检查端点（websockets 方案没有）"""
    return {"status": "ok", "langserver": _LANGSERVER}


# ──────────────────────────────────────────
# WebSocket 端点
# ──────────────────────────────────────────
@app.websocket("/lsp")
async def lsp_endpoint(ws: WebSocket):
    """每个 WebSocket 连接启动一个 pyright 进程，双向桥接"""
    await ws.accept()

    pyright = start_pyright()
    loop = asyncio.get_event_loop()

    async def ws_to_pyright():
        """前端 → Pyright（注入 rootUri，重写虚拟路径为真实路径）"""
        try:
            while True:
                raw = await ws.receive_text()
                # 虚拟路径 → 磁盘真实路径
                text = _rewrite_to_real(raw)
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
        except WebSocketDisconnect:
            pass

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
            await ws.send_text(text)

    try:
        await asyncio.gather(ws_to_pyright(), pyright_to_ws())
    finally:
        pyright.kill()
