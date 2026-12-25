"""阶段2：会话状态与 Pyright 消息路由

内部模块，不单独运行；由 bridge_server.py 调用。
"""

import asyncio
import json

from fastapi import WebSocket

import pyright_manager
from completion_ranking import _reorder_completions
from lsp_framing import _read_lsp_message, _write_lsp_message
from virtual_paths import _extract_session, _rewrite_to_virtual


# ──────────────────────────────────────────
# 全局状态
# ──────────────────────────────────────────
_sessions: dict[str, WebSocket] = {}       # session_id → ws 连接
_id_map: dict[int, tuple[str, int]] = {}   # 全局id → (session_id, 原始id)
_global_id: int = 0
_reader_task: asyncio.Task | None = None


# ──────────────────────────────────────────
# 后台 reader——从 Pyright stdout 路由到正确的用户
# ──────────────────────────────────────────
async def _pyright_reader() -> None:
    loop = asyncio.get_event_loop()

    while True:
        try:
            body = await loop.run_in_executor(
                None, _read_lsp_message, pyright_manager._pyright.stdout
            )
        except Exception as e:
            print(f"  [reader] 读取异常: {e}")
            break
        if body is None:
            print("  [reader] Pyright stdout 关闭")
            break
        try:
            data = json.loads(body)
        except Exception as e:
            print(f"  [reader] JSON 解析失败: {e}")
            continue

        # ① Pyright 服务端请求（有 id + method，不在映射表）——必须回响应
        if "id" in data and "method" in data and data["id"] not in _id_map:
            resp = {"jsonrpc": "2.0", "id": data["id"], "result": None}
            if data["method"] == "workspace/configuration":
                n = len(data.get("params", {}).get("items", []))
                resp["result"] = [{}] * max(n, 1)
            print(f"  [reader] → 回复服务端请求: {data['method']}")
            try:
                _write_lsp_message(
                    pyright_manager._pyright.stdin, json.dumps(resp).encode()
                )
            except (BrokenPipeError, OSError):
                pass
            continue

        # ② 响应消息（有 id）——按 ID 映射表路由
        if "id" in data and data["id"] in _id_map:
            session_id, original_id = _id_map.pop(data["id"])
            data["id"] = original_id
            _reorder_completions(data)
            ws = _sessions.get(session_id)
            if ws:
                text = json.dumps(data, ensure_ascii=False)
                text = _rewrite_to_virtual(text, session_id)
                try:
                    await ws.send_text(text)
                except Exception:
                    pass
            continue

        # ③ 通知消息——从 URI 提取 session_id 路由
        if "method" in data:
            params = data.get("params")
            if not isinstance(params, dict):
                continue
            uri = params.get("uri", "")
            if not uri:
                uri = params.get("textDocument", {}).get("uri", "")
            sid = _extract_session(uri)
            if sid and sid in _sessions:
                text = json.dumps(data, ensure_ascii=False)
                text = _rewrite_to_virtual(text, sid)
                try:
                    await _sessions[sid].send_text(text)
                except Exception:
                    pass


def ensure_reader() -> None:
    """确保后台 reader 任务已启动。"""
    global _reader_task
    if _reader_task is None or _reader_task.done():
        _reader_task = asyncio.create_task(_pyright_reader())
