"""LSP 请求类消息模板 —— 可直接复制作为请求字典

内部模块，不单独运行；由 lsp_messages.py 导入并展示。
"""

URI = "file:///workspace/demo.py"


# ──────────────────────────────────────────
# 请求类
# ──────────────────────────────────────────

# 初始化（连接后第一条消息）
INITIALIZE = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "processId": None,
        "capabilities": {
            "textDocument": {
                "completion": {"completionItem": {"snippetSupport": True}},
                "hover": {"contentFormat": ["markdown", "plaintext"]},
            },
        },
        "rootUri": None,
    },
}

# 代码补全
COMPLETION = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "textDocument/completion",
    "params": {
        "textDocument": {"uri": URI},
        "position": {"line": 5, "character": 8},  # 光标位置（0-based）
    },
}

# 悬浮文档（鼠标悬停）
HOVER = {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "textDocument/hover",
    "params": {
        "textDocument": {"uri": URI},
        "position": {"line": 1, "character": 4},
    },
}

# 跳转到定义
DEFINITION = {
    "jsonrpc": "2.0",
    "id": 4,
    "method": "textDocument/definition",
    "params": {
        "textDocument": {"uri": URI},
        "position": {"line": 3, "character": 2},
    },
}

# 查找所有引用
REFERENCES = {
    "jsonrpc": "2.0",
    "id": 5,
    "method": "textDocument/references",
    "params": {
        "textDocument": {"uri": URI},
        "position": {"line": 3, "character": 2},
        "context": {"includeDeclaration": True},
    },
}

# 文档符号（大纲）
DOCUMENT_SYMBOLS = {
    "jsonrpc": "2.0",
    "id": 6,
    "method": "textDocument/documentSymbol",
    "params": {
        "textDocument": {"uri": URI},
    },
}

# 代码折叠
FOLDING_RANGE = {
    "jsonrpc": "2.0",
    "id": 7,
    "method": "textDocument/foldingRange",
    "params": {
        "textDocument": {"uri": URI},
    },
}

# 重命名
RENAME = {
    "jsonrpc": "2.0",
    "id": 8,
    "method": "textDocument/rename",
    "params": {
        "textDocument": {"uri": URI},
        "position": {"line": 3, "character": 2},
        "newName": "new_function_name",
    },
}
