"""LSP 客户端封装 —— 内部模块，不单独运行；由 ws_client.py 调用"""

import json


class LSPClient:
    """LSP 客户端，封装 LSP 协议消息"""

    def __init__(self, ws):
        self.ws = ws
        self._id = 0

    async def request(self, method: str, params: dict) -> dict | None:
        """发送 LSP 请求并等待响应"""
        self._id += 1
        msg = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params})
        await self.ws.send(msg)

        # 等待带相同 id 的响应
        while True:
            raw = await self.ws.recv()
            data = json.loads(raw)
            if data.get("id") == self._id:
                return data.get("result")
            # 诊断推送没有 id，打印出来
            if "method" in data and data["method"] == "textDocument/publishDiagnostics":
                diags = data["params"]["diagnostics"]
                for d in diags:
                    line = d["range"]["start"]["line"] + 1
                    col = d["range"]["start"]["character"] + 1
                    level = {1: "ERROR", 2: "WARNING", 3: "INFO"}.get(d["severity"], "?")
                    print(f"  [{level}] 第 {line} 行 {col} 列: {d['message']}")

    async def notify(self, method: str, params: dict) -> None:
        """发送 LSP 通知（无返回值）"""
        msg = json.dumps({"jsonrpc": "2.0", "method": method, "params": params})
        await self.ws.send(msg)

    async def initialize(self) -> None:
        """初始化 LSP 连接"""
        result = await self.request("initialize", {
            "processId": None,
            "capabilities": {
                "textDocument": {
                    "completion": {"completionItem": {"snippetSupport": True}},
                    "hover": {"contentFormat": ["markdown", "plaintext"]},
                },
            },
            "rootUri": None,
        })
        print(f"初始化完成，服务器能力: {json.dumps(result.get('capabilities', {}), ensure_ascii=False)[:200]}...")

        await self.notify("initialized", {})

    async def open_document(self, uri: str, text: str, language: str = "python") -> None:
        """打开文档（触发 Pyright 分析）"""
        await self.notify("textDocument/didOpen", {
            "textDocument": {
                "uri": uri,
                "languageId": language,
                "version": 1,
                "text": text,
            },
        })

    async def completion(self, uri: str, line: int, char: int) -> list[dict]:
        """请求代码补全"""
        result = await self.request("textDocument/completion", {
            "textDocument": {"uri": uri},
            "position": {"line": line, "character": char},
        })
        return result.get("items", []) if result else []

    async def hover(self, uri: str, line: int, char: int) -> dict | None:
        """请求悬浮文档"""
        return await self.request("textDocument/hover", {
            "textDocument": {"uri": uri},
            "position": {"line": line, "character": char},
        })
