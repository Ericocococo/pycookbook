"""阶段2：共享一个 Pyright —— FastAPI 桥接核心处理

内部模块，不单独运行；由 bridge.py 导入 app 并启动。
"""

import json
import uuid

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

import message_router
import pyright_manager
from lsp_framing import _write_lsp_message
from virtual_paths import _rewrite_to_real

app = FastAPI(title="阶段2：共享一个 Pyright")


# ──────────────────────────────────────────
# WebSocket 端点
# ──────────────────────────────────────────
@app.websocket("/lsp")
async def lsp_endpoint(ws: WebSocket):
    await ws.accept()
    session_id = uuid.uuid4().hex[:8]
    message_router._sessions[session_id] = ws
    print(f"[阶段2] 新连接 session={session_id}，当前 {len(message_router._sessions)} 个用户")

    init_result = await pyright_manager._initialize_pyright()

    message_router.ensure_reader()

    try:
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            method = msg.get("method", "")

            if method == "initialize":
                resp = {
                    "jsonrpc": "2.0",
                    "id": msg.get("id"),
                    "result": init_result.get("result", {"capabilities": {}}),
                }
                await ws.send_text(json.dumps(resp, ensure_ascii=False))
                continue

            if method == "initialized":
                continue

            # URI 重写：虚拟前缀 → 真实前缀
            text = json.dumps(msg, ensure_ascii=False)
            text = _rewrite_to_real(text, session_id)
            msg = json.loads(text)

            # 请求 ID 重写
            if "id" in msg:
                message_router._global_id += 1
                message_router._id_map[message_router._global_id] = (session_id, msg["id"])
                msg["id"] = message_router._global_id

            _write_lsp_message(
                pyright_manager._pyright.stdin,
                json.dumps(msg, ensure_ascii=False).encode(),
            )

    except WebSocketDisconnect:
        pass
    finally:
        message_router._sessions.pop(session_id, None)
        print(f"[阶段2] session={session_id} 断开，剩余 {len(message_router._sessions)} 个用户")
