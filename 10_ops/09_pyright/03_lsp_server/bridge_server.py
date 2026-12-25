"""Pyright LSP WebSocket 桥接服务（同步版）核心处理

内部模块，不单独运行；由 02_lsp_bridge_sync.py 启动。
"""

import json
import shutil
import subprocess
import sys
import threading

from custom_completions import CUSTOM_COMPLETIONS
from lsp_framing import _read_lsp_message, _write_lsp_message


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
# WebSocket 处理（同步版）
# ──────────────────────────────────────────
def lsp_handler(ws) -> None:
    """
    每个连接启动一个 pyright 进程，
    两个子线程分别处理 ws→pyright 和 pyright→ws 方向。
    """
    pyright = subprocess.Popen(
        [_LANGSERVER, "--stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )

    def ws_to_pyright():
        """前端 → Pyright（同步读 ws，写 pyright stdin）"""
        try:
            for message in ws:                          # sync for 遍历 websocket
                pyright.stdin.write(message.encode())   # sync 写管道
                pyright.stdin.flush()
        except Exception:
            pass

    def pyright_to_ws():
        """Pyright → 前端（同步读 stdout，拦截注入后写 ws）"""
        while True:
            body = _read_lsp_message(pyright.stdout)
            if body is None:
                break
            data = json.loads(body)

            # 拦截补全响应，注入自定义函数，按 sortText 排序
            if "result" in data and isinstance(data.get("result"), dict):
                items = data["result"].get("items")
                if items is not None:
                    items.extend(CUSTOM_COMPLETIONS)
                    items.sort(key=lambda i: i.get("sortText", "99"))

            ws.send(json.dumps(data, ensure_ascii=False))  # sync 写 websocket

    t1 = threading.Thread(target=ws_to_pyright, daemon=True)
    t2 = threading.Thread(target=pyright_to_ws, daemon=True)
    t1.start()
    t2.start()

    try:
        t1.join()
        t2.join()
    finally:
        pyright.kill()
