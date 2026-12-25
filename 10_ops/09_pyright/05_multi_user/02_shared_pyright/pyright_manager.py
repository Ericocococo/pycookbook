"""阶段2：共享 Pyright 的进程管理与初始化

内部模块，不单独运行；由 message_router.py 与 bridge_server.py 调用。
"""

import asyncio
import json
import shutil
import subprocess
import sys

from lsp_framing import _read_lsp_message, _write_lsp_message
from virtual_paths import _WORKSPACE_URI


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
# 全局状态
# ──────────────────────────────────────────
_pyright: subprocess.Popen | None = None
_initialized: bool = False
_init_result: dict | None = None
_init_lock = asyncio.Lock()


# ──────────────────────────────────────────
# Pyright 生命周期
# ──────────────────────────────────────────
def _ensure_pyright() -> None:
    """确保 Pyright 进程已启动。进程崩溃时重置初始化状态。"""
    global _pyright, _initialized
    if _pyright is None or _pyright.poll() is not None:
        _pyright = subprocess.Popen(
            [_LANGSERVER, "--stdio"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        _initialized = False
        print("[阶段2] Pyright 进程已启动")


async def _initialize_pyright() -> dict:
    """发送 LSP initialize（只做一次），用 Lock 防并发竞态。"""
    global _initialized, _init_result

    async with _init_lock:
        if _initialized:
            return _init_result

        _ensure_pyright()
        loop = asyncio.get_event_loop()

        init_msg = json.dumps({
            "jsonrpc": "2.0",
            "id": 0,
            "method": "initialize",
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
        _write_lsp_message(_pyright.stdin, init_msg.encode())

        body = await loop.run_in_executor(None, _read_lsp_message, _pyright.stdout)
        _init_result = json.loads(body)

        notif = json.dumps({"jsonrpc": "2.0", "method": "initialized", "params": {}})
        _write_lsp_message(_pyright.stdin, notif.encode())

        _initialized = True
        print("[阶段2] Pyright 初始化完成")
        return _init_result
