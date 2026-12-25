"""LSP 通知类消息模板 —— 无需响应的单向消息

内部模块，不单独运行；由 lsp_messages.py 导入并展示。
"""

from lsp_request_templates import URI

# ──────────────────────────────────────────
# 通知类
# ──────────────────────────────────────────

# 初始化完成（收到 initialize 响应后发送）
INITIALIZED = {
    "jsonrpc": "2.0",
    "method": "initialized",
    "params": {},
}

# 打开文档
DID_OPEN = {
    "jsonrpc": "2.0",
    "method": "textDocument/didOpen",
    "params": {
        "textDocument": {
            "uri": URI,
            "languageId": "python",
            "version": 1,
            "text": 'print("hello")',
        },
    },
}

# 文档内容变更
DID_CHANGE = {
    "jsonrpc": "2.0",
    "method": "textDocument/didChange",
    "params": {
        "textDocument": {"uri": URI, "version": 2},
        "contentChanges": [{"text": 'print("world")'}],
    },
}

# 关闭文档
DID_CLOSE = {
    "jsonrpc": "2.0",
    "method": "textDocument/didClose",
    "params": {
        "textDocument": {"uri": URI},
    },
}

# 关闭服务
SHUTDOWN = {
    "jsonrpc": "2.0",
    "id": 99,
    "method": "shutdown",
    "params": {},
}

EXIT = {
    "jsonrpc": "2.0",
    "method": "exit",
    "params": {},
}
