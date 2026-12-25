"""⑥ 代码补全 —— 发一个请求，拿回补全列表

运行: python 06_lsp_completion.py

前面学了怎么启动 Pyright、怎么初始化、怎么打开文件。
现在请求代码补全——告诉 Pyright 光标在哪，它告诉你该补什么。

演示：
  ① 完整的 初始化→开文件→请求补全 流程
  ② 理解 LSP 三种消息：请求（有 id）、通知（无 id）、推送（服务器主动发）
"""

import shutil
import subprocess

from lsp_framing import read_message, send_message


def demo():
    exe = shutil.which("pyright-langserver")
    p = subprocess.Popen([exe, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    # ① 初始化
    send_message(p, {"jsonrpc": "2.0", "id": 1, "method": "initialize",
              "params": {"processId": None, "capabilities": {}, "rootUri": None}})
    while True:
        msg = read_message(p)
        print(msg)
        if msg and msg.get("id") == 1:
            break

    print()
    send_message(p, {"jsonrpc": "2.0", "method": "initialized", "params": {}})

    print()
    # ② 打开文件
    # code 是多行代码，\n 分行。三行分别是 line 0 / 1 / 2（从 0 数）：
    #   line 0: print('hello')
    #   line 1: x = [1, 2, 3]      ← x 是 list，有 append/extend/pop 等方法
    #   line 2: x.                 ← 光标停在这，待会请求补全 x 的成员
    code = "print('hello')\nx = [1, 2, 3]\nx."
    send_message(p, {
        "jsonrpc": "2.0",
        "method": "textDocument/didOpen",
        "params": {
            "textDocument": {
                "uri": "file:///demo.py",  # 文件标识
                "languageId": "python",  # 按 Python 规则检查
                "version": 1,  # 首次打开版本号为 1
                "text": code  # 完整代码内容
            },
        }})
    # didOpen 是通知，Pyright 收到后先分析、推 publishDiagnostics（下面等它），
    # 分析完文档它才知道 x 是 list，第 ③ 步请求补全才能给出 list 的方法

    """
    {'jsonrpc': '2.0', 'method': 'window/logMessage', 'params': {'type': 3, 'message': 'Starting service instance "<default>"'}}
    {'jsonrpc': '2.0', 'method': 'window/logMessage', 'params': {'type': 3, 'message': 'No include entries specified; assuming \\<default workspace root>'}}
    {'jsonrpc': '2.0', 'method': 'window/logMessage', 'params': {'type': 3, 'message': 'Auto-excluding **/node_modules'}}
    {'jsonrpc': '2.0', 'method': 'window/logMessage', 'params': {'type': 3, 'message': 'Auto-excluding **/__pycache__'}}
    {'jsonrpc': '2.0', 'method': 'window/logMessage', 'params': {'type': 3, 'message': 'Auto-excluding **/.*'}}
    {'jsonrpc': '2.0', 'method': 'window/logMessage', 'params': {'type': 3, 'message': 'Assuming Python version 3.12.13.final.0'}}
    {'jsonrpc': '2.0', 'method': 'window/logMessage', 'params': {'type': 1, 'message': 'File or directory "\\<default workspace root>" does not exist.'}}
    {'jsonrpc': '2.0', 'method': 'window/logMessage', 'params': {'type': 3, 'message': 'No source files found.'}}
    {'jsonrpc': '2.0', 'method': 'textDocument/publishDiagnostics', 'params': {'uri': 'file:///demo.py', 'version': 1, 'diagnostics': [{'range': {'start': {'line': 2, 'character': 1}, 'end': {'line': 2, 'character': 2}}, 'message': 'Expected attribute name after "."', 'severity': 1, 'source': 'Pyright'}]}}
      诊断: 第3行2列 — Expected attribute name after "."
    """
    # 诊断推送响应示例见 completion_fixtures.py
    # 注意：这个"错误"是我们故意留的——写 x. 就是为了触发补全，
    # 语法上确实不完整，但正好让 Pyright 知道"你想访问 x 的成员"，
    # 第 ③ 步请求补全时它就会列出 list 的所有方法

    # 等诊断推送
    #
    # ⚠ 澄清：补全 ≠ 必须先有诊断，两者是独立的功能。
    #   - 诊断 publishDiagnostics：Pyright didOpen 后【主动推】，你不请求也会来
    #   - 补全 completion：你【主动请求】，跟诊断无关
    #
    # 那这里为什么要等诊断？——把它当作"Pyright 分析完了"的信号。
    #   didOpen 后 Pyright 要花一点时间解析文档（才知道 x 是 list）。
    #   收到诊断推送 = 分析结束，这时再请求补全，结果最准最全。
    #   如果 didOpen 后立刻请求补全，可能 Pyright 还没分析完，返回空或不全。
    #
    # 所以：不是"补全必须先诊断"，而是"最好等分析完"，诊断恰好是那个信号。
    while True:
        msg = read_message(p)
        print(msg)
        if msg and msg.get("method") == "textDocument/publishDiagnostics":
            diags = msg["params"]["diagnostics"]
            if diags:
                for d in diags:
                    line = d["range"]["start"]["line"] + 1
                    col = d["range"]["start"]["character"] + 1
                    print(f"  诊断: 第{line}行{col}列 — {d['message']}")
            break

    print()
    # ③ 请求补全
    print("\n③ 请求补全（光标在 x. 后面）...")
    send_message(p, {
        "jsonrpc": "2.0",
        "id": 99,  # 请求 id，随便取（这里 99），响应会带回同样的 id
        "method": "textDocument/completion",  # 方法名：请求代码补全
        "params": {
            "textDocument": {"uri": "file:///demo.py"},  # 对哪个文件（要和 didOpen 的 uri 一致）
            # position = 光标位置，告诉 Pyright"在这里补什么"
            #   line 2      = 第 3 行（从 0 数），即 "x." 那行
            #   character 2 = 第 3 列（从 0 数），即 . 后面的位置
            # 组合起来：光标停在 "x." 的点号后面 → Pyright 返回 x（list）的所有成员
            "position": {"line": 2, "character": 2},
        }})
    # completion 是【请求】（有 id 99），所以下面用 while 等 id==99 的响应，
    # 响应的 result.items 就是补全列表（append/extend/pop/...）
    # 补全响应节选与完整响应数据见 completion_fixtures.py

    while True:
        msg = read_message(p)
        print(msg)
        if msg and msg.get("id") == 99:
            items = msg["result"]["items"]
            print(f"  收到 {len(items)} 个补全项：")
            for item in items[:8]:
                print(f"    · {item['label']:<20} {item.get('detail', '')}")
            break

    p.kill()
    p.wait()


if __name__ == "__main__":
    demo()
