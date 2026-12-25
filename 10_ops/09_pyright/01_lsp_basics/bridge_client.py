"""⑧ 桥接客户端核心流程 —— 通过 WebSocket 连 bridge 并发送 LSP 请求

内部模块，不单独运行；由 08_02_bridge_client.py 调用。
"""

import json
import queue
import threading

from websockets.sync.client import connect

from lsp_framing import make_lsp_message


# ──────────────────────────────────────────
# LSP 消息工具
# ──────────────────────────────────────────
def _wait_for(q: queue.Queue, predicate, timeout: float = 10.0) -> dict | None:
    """从 queue 里取消息，直到 predicate(msg) 为真，返回该消息。
    不匹配的消息打印后丢弃（日志类），超时返回 None。
    """
    while True:
        try:
            msg = q.get(timeout=timeout)
        except queue.Empty:
            print("  超时，未收到期望的响应")
            return None
        if predicate(msg):
            return msg
        # 不匹配的消息打印出来
        method = msg.get("method", "")
        msg_id = msg.get("id", "-")
        if method:
            print(f"  [跳过] {method}  {msg.get('params', '')}")
        else:
            print(f"  [跳过] id={msg_id}  {msg}")


# ──────────────────────────────────────────
# 客户端主流程
# ──────────────────────────────────────────
def run_client(host: str, port: int):
    url = f"ws://{host}:{port}"
    print(f"连接 bridge:  {url}\n")

    with connect(url) as ws:
        # ── recv 线程：一直收，全部扔进 queue ──
        q: queue.Queue[dict] = queue.Queue()

        def recv_loop():
            try:
                for raw in ws:
                    data = json.loads(raw)
                    print('----', data)
                    q.put(data)
            except Exception:
                pass  # 连接关闭时退出

        t = threading.Thread(target=recv_loop, daemon=True)
        t.start()

        # ── ① initialize ──
        print("① initialize")
        ws.send(make_lsp_message({
            "jsonrpc": "2.0", "id": 1,
            "method": "initialize",
            "params": {"processId": None, "capabilities": {}, "rootUri": None},
        }))
        resp = _wait_for(q, lambda m: m.get("id") == 1)
        if resp:
            print(f"  握手成功\n")

        # ── ② initialized ──
        print("② initialized（通知）")
        ws.send(make_lsp_message({
            "jsonrpc": "2.0",
            "method": "initialized",
            "params": {},
        }))
        print("  已发送\n")

        # ── ③ didOpen —— 故意给错误代码，触发诊断 ──
        code = "import os\nx: int = 'hello'\nx."
        print(f"③ didOpen（代码: {code!r}）")
        ws.send(make_lsp_message({
            "jsonrpc": "2.0",
            "method": "textDocument/didOpen",
            "params": {
                "textDocument": {
                    "uri": "file:///demo.py",
                    "languageId": "python",
                    "version": 1,
                    "text": code,
                },
            },
        }))

        # 等诊断推送
        diag_msg = _wait_for(
            q, lambda m: m.get("method") == "textDocument/publishDiagnostics")

        # 诊断推送示例见 response_fixtures.py
        if diag_msg:
            diags = diag_msg["params"]["diagnostics"]
            print(f"  收到 {len(diags)} 条诊断:")
            for d in diags:
                line = d["range"]["start"]["line"] + 1
                col = d["range"]["start"]["character"] + 1
                print(f"    第{line}行{col}列 — {d['message']}")
        print()

        # ── ④ 请求补全（光标在 x. 后面） ──
        print("④ textDocument/completion（光标在 x. 后）")
        ws.send(make_lsp_message({
            "jsonrpc": "2.0", "id": 99,
            "method": "textDocument/completion",
            "params": {
                "textDocument": {"uri": "file:///demo.py"},
                "position": {"line": 2, "character": 2},
            },
        }))

        comp_msg = _wait_for(q, lambda m: m.get("id") == 99)
        if comp_msg:
            items = comp_msg["result"]["items"]
            print(f"  收到 {len(items)} 个补全项")

            # 按 sortText 前缀分：00 = 自定义注入，09/11/13 = Pyright 原生
            custom = [i for i in items if i.get("sortText", "").startswith("00.")]
            native = [i for i in items if not i.get("sortText", "").startswith("00.")]

            # Pyright 原生补全（按 sortText 排序，取前 5 个公开成员）
            native.sort(key=lambda i: i.get("sortText", ""))
            print("\n  Pyright 原生（前 5 项）:")
            for item in native[:5]:
                print(f"    · {item['label']:<20} kind={item.get('kind', '?')}  sortText={item.get('sortText', '')}")

            # bridge 注入的自定义补全
            if custom:
                print(f"\n  bridge 注入的自定义补全（{len(custom)} 项）:")
                for item in custom:
                    print(f"    ★ {item['label']:<20} {item.get('detail', '')}")
            else:
                print("\n  ⚠ 未找到自定义补全项，bridge 注入可能失败")

    print("\n客户端结束")
