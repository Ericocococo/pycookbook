"""⑧ 桥接服务核心处理 —— WebSocket ↔ Pyright 双向转发

内部模块，不单独运行；由 08_01_bridge.py 的 WebSocket 服务调用。
"""

import json
import shutil
import subprocess
import threading

from custom_completions import CUSTOM_COMPLETIONS
from lsp_framing import read_lsp_message

_LANGSERVER = shutil.which("pyright-langserver")


# ──────────────────────────────────────────
# 每个 WebSocket 连接的处理
# ──────────────────────────────────────────
def handle(ws):
    """启动 Pyright，双向转发 WebSocket ↔ Pyright"""
    addr = ws.request.headers.get("Host", "?")
    print(f"[连接] 客户端接入: {addr}")

    pyright = subprocess.Popen(
        [_LANGSERVER, "--stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    print(f"[Pyright] 进程已启动, pid={pyright.pid}")

    def ws_to_pyright():
        try:
            for message in ws:
                print('message', message)
                data = json.loads(message.split("\r\n\r\n", 1)[-1])
                method = data.get("method", "")
                msg_id = data.get("id", "-")
                print(f"  [客户端→Pyright] id={msg_id}  {method}")
                pyright.stdin.write(message.encode())
                pyright.stdin.flush()
        except Exception:
            pass
        print("[连接] 客户端断开")

    def pyright_to_ws():
        while True:
            body = read_lsp_message(pyright.stdout)
            if body is None:
                break
            data = json.loads(body)
            print('data', data)

            method = data.get("method", "")
            msg_id = data.get("id", "-")

            injected = False
            if "result" in data and isinstance(data.get("result"), dict):
                items = data["result"].get("items")
                if items is not None:
                    items.extend(CUSTOM_COMPLETIONS)
                    injected = True

            if injected:
                print(f"  [Pyright→客户端] id={msg_id}  补全响应（已注入 {len(CUSTOM_COMPLETIONS)} 项自定义补全）")
            elif method:
                print(f"  [Pyright→客户端] {method}")
            else:
                print(f"  [Pyright→客户端] id={msg_id}  响应")

            ws.send(json.dumps(data, ensure_ascii=False))

    t1 = threading.Thread(target=ws_to_pyright, daemon=True)
    t2 = threading.Thread(target=pyright_to_ws, daemon=True)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    pyright.kill()
    pyright.wait()
    print(f"[Pyright] 进程已退出, pid={pyright.pid}")
