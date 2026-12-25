"""
LSP JSON-RPC 消息格式参考

运行：python lsp_messages.py（仅打印 LSP 消息格式参考）

掌握：
  - LSP 协议的请求/响应/通知三种消息格式
  - 常用 LSP 方法的参数结构
  - 可以直接复制这些字典作为请求模板

规范：https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/
"""

# ──────────────────────────────────────────
# 消息格式说明
# ──────────────────────────────────────────
"""
三种消息类型：

1. 请求（Request）    → 有 id，期待响应
   {"jsonrpc":"2.0", "id":1, "method":"...", "params":{...}}

2. 响应（Response）   → 带与请求相同的 id
   {"jsonrpc":"2.0", "id":1, "result":{...}}

3. 通知（Notification） → 无 id，无响应
   {"jsonrpc":"2.0", "method":"...", "params":{...}}
"""

from lsp_request_templates import (
    URI,
    INITIALIZE, COMPLETION, HOVER, DEFINITION, REFERENCES,
    DOCUMENT_SYMBOLS, FOLDING_RANGE, RENAME,
)
from lsp_notification_templates import (
    INITIALIZED, DID_OPEN, DID_CHANGE, DID_CLOSE, SHUTDOWN, EXIT,
)
from lsp_enums import COMPLETION_KIND, SEVERITY

# ──────────────────────────────────────────
# main（仅展示消息格式）
# ──────────────────────────────────────────
if __name__ == "__main__":
    import json
    print("LSP JSON-RPC 消息格式参考\n")

    for name in ["INITIALIZE", "COMPLETION", "HOVER", "DID_OPEN", "DID_CHANGE"]:
        msg = globals()[name]
        print(f"── {name} ──")
        print(json.dumps(msg, indent=2, ensure_ascii=False))
        print()
