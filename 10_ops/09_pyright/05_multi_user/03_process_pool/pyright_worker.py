"""Worker：一个 Pyright 进程 + 路由状态（内部模块，不单独运行）"""
import asyncio
import json
import subprocess

from fastapi import WebSocket

from completion_ranking import _reorder_completions
from langserver import _LANGSERVER
from lsp_framing import _read_lsp_message, _write_lsp_message
from virtual_paths import _WORKSPACE_URI, _extract_session, _rewrite_to_real, _rewrite_to_virtual


class PyrightWorker:

    def __init__(self, worker_id: int):
        self.worker_id = worker_id
        self.process: subprocess.Popen | None = None
        self.sessions: dict[str, WebSocket] = {}
        self.id_map: dict[int, tuple[str, int]] = {}
        self.global_id: int = worker_id * 1_000_000
        self.initialized: bool = False
        self.init_result: dict | None = None
        self.reader_task: asyncio.Task | None = None

    @property
    def load(self) -> int:
        return len(self.sessions)

    def start(self) -> None:
        if self.process is None or self.process.poll() is not None:
            self.process = subprocess.Popen(
                [_LANGSERVER, "--stdio"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            )
            self.initialized = False
            print(f"  Worker-{self.worker_id} Pyright 已启动")

    async def initialize(self) -> dict:
        if self.initialized:
            return self.init_result
        self.start()
        loop = asyncio.get_event_loop()

        init_msg = json.dumps({
            "jsonrpc": "2.0", "id": 0, "method": "initialize",
            "params": {
                "processId": None,
                "capabilities": {
                    "textDocument": {
                        "completion": {"completionItem": {"snippetSupport": True}},
                        "hover": {"contentFormat": ["markdown", "plaintext"]},
                        "publishDiagnostics": {"relatedInformation": True},
                    },
                },
                "rootUri": _WORKSPACE_URI,
            },
        })
        _write_lsp_message(self.process.stdin, init_msg.encode())
        body = await loop.run_in_executor(None, _read_lsp_message, self.process.stdout)
        self.init_result = json.loads(body)

        notif = json.dumps({"jsonrpc": "2.0", "method": "initialized", "params": {}})
        _write_lsp_message(self.process.stdin, notif.encode())
        self.initialized = True
        return self.init_result

    def ensure_reader(self) -> None:
        if self.reader_task is None or self.reader_task.done():
            self.reader_task = asyncio.create_task(self._reader_loop())

    async def _reader_loop(self) -> None:
        loop = asyncio.get_event_loop()
        while True:
            try:
                body = await loop.run_in_executor(
                    None, _read_lsp_message, self.process.stdout
                )
            except Exception:
                break
            if body is None:
                break
            try:
                data = json.loads(body)
            except Exception:
                continue

            # ① 服务端请求——回响应
            if "id" in data and "method" in data and data["id"] not in self.id_map:
                resp = {"jsonrpc": "2.0", "id": data["id"], "result": None}
                if data["method"] == "workspace/configuration":
                    n = len(data.get("params", {}).get("items", []))
                    resp["result"] = [{}] * max(n, 1)
                try:
                    _write_lsp_message(self.process.stdin, json.dumps(resp).encode())
                except (BrokenPipeError, OSError):
                    pass
                continue

            # ② 响应——按 ID 映射路由
            if "id" in data and data["id"] in self.id_map:
                session_id, original_id = self.id_map.pop(data["id"])
                data["id"] = original_id
                _reorder_completions(data)
                ws = self.sessions.get(session_id)
                if ws:
                    text = json.dumps(data, ensure_ascii=False)
                    text = _rewrite_to_virtual(text, session_id)
                    try:
                        await ws.send_text(text)
                    except Exception:
                        pass
                continue

            # ③ 通知——从 URI 提取 session 路由
            if "method" in data:
                params = data.get("params")
                if not isinstance(params, dict):
                    continue
                uri = params.get("uri", "")
                if not uri:
                    uri = params.get("textDocument", {}).get("uri", "")
                sid = _extract_session(uri)
                if sid and sid in self.sessions:
                    text = json.dumps(data, ensure_ascii=False)
                    text = _rewrite_to_virtual(text, sid)
                    try:
                        await self.sessions[sid].send_text(text)
                    except Exception:
                        pass

    def send_to_pyright(self, session_id: str, msg: dict) -> None:
        text = json.dumps(msg, ensure_ascii=False)
        text = _rewrite_to_real(text, session_id)
        msg = json.loads(text)

        if "id" in msg:
            self.global_id += 1
            self.id_map[self.global_id] = (session_id, msg["id"])
            msg["id"] = self.global_id

        _write_lsp_message(
            self.process.stdin,
            json.dumps(msg, ensure_ascii=False).encode(),
        )

    def close_session(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)
