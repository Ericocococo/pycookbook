"""阶段1：一连接一进程 —— FastAPI 桥接核心处理

内部模块，不单独运行；由 bridge.py 导入 app 并启动。
"""

import asyncio
import json
import shutil
import subprocess
import sys

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from completion_ranking import _reorder_completions
from lsp_framing import _read_lsp_message, _write_lsp_message
from virtual_paths import _WORKSPACE_URI, _rewrite_to_real, _rewrite_to_virtual

app = FastAPI(title="阶段1：一连接一进程")


# ──────────────────────────────────────────
# 定位 pyright-langserver
# ──────────────────────────────────────────
def _find_langserver() -> str:
    path = shutil.which("pyright-langserver")
    if path:
        return path
    print("错误：找不到 pyright-langserver，请先安装：npm install -g pyright")
    sys.exit(1)


_LANGSERVER = _find_langserver()


# ──────────────────────────────────────────
# WebSocket 端点
# ──────────────────────────────────────────
@app.websocket("/lsp")
async def lsp_endpoint(ws: WebSocket):
    """每个连接启动一个 Pyright 进程，一对一绑定"""
    await ws.accept()
    print(f"[阶段1] 新连接，启动独立 Pyright 进程")

    pyright = subprocess.Popen(
        [_LANGSERVER, "--stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    loop = asyncio.get_event_loop()

    async def ws_to_pyright():
        """前端 → Pyright（注入 rootUri，重写路径）"""
        try:
            while True:
                raw = await ws.receive_text()
                text = _rewrite_to_real(raw)
                # 拦截 initialize，注入 rootUri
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
        """Pyright → 前端（回写虚拟路径，补全排序）"""
        while True:
            body = await loop.run_in_executor(
                None, _read_lsp_message, pyright.stdout
            )
            if body is None:
                break
            text = _rewrite_to_virtual(body.decode())
            data = json.loads(text)
            _reorder_completions(data)
            await ws.send_text(json.dumps(data, ensure_ascii=False))

    try:
        await asyncio.gather(ws_to_pyright(), pyright_to_ws())
    finally:
        pyright.kill()
        print(f"[阶段1] 连接断开，Pyright 进程已回收")
