"""LSP 消息硬编码示例数据 —— 演示中的请求、响应与诊断推送参考

内部模块，不单独运行；演示脚本运行时使用代码动态构造的消息，
这些字典供对照阅读消息格式。
"""

# ── 发送的 initialize 请求（你问 Pyright："你能干啥"）──
SEND = {
    "jsonrpc": "2.0",                              # JSON-RPC 协议版本，固定 2.0
    "id": 1,                                       # 请求编号，响应会带回同样的 id 让你对上号
    "method": "initialize",                        # 方法名：LSP 规定连上后第一个必须发 initialize
    "params": {                                    # 该方法的参数
        "processId": None,                         # 客户端进程 PID，None=不告诉它（它就不监控父进程存活）
        "capabilities": {},                        # 客户端支持的能力，空={}=我啥都不特别声明，用默认
        "rootUri": None                            # 项目根目录 URI，None=不指定（单文件场景够用）
    }
}

# ── 收到的响应（Pyright 回你一份"能力清单" capabilities）──
# 对照编辑器 5 大功能：
#   completionProvider  → 自动补全（触发字符 . [ " '）
#   hoverProvider       → 悬浮文档
#   definitionProvider  → 跳转定义
#   renameProvider      → 重命名
#   textDocumentSync: 2 → 增量同步文档（才能持续检查、画波浪线）
RECEIVE = {
    'jsonrpc': '2.0',                              # JSON-RPC 协议版本，固定 2.0
    'id': 1,                                       # 对应请求的 id，表示"这是 id=1 请求的回复"
    'result': {                                    # 响应结果（请求成功时有 result，失败时有 error）
        'capabilities': {                          # 能力清单：Pyright 支持哪些功能
            # textDocumentSync=2 → 增量同步：文档改动时只发变化的部分（1=全量，0=不同步）
            # 这是"红色波浪线"的基础——文档持续同步，Pyright 才能实时检查
            'textDocumentSync': 2,

            # 跳转到定义：Ctrl+点击函数名，跳到它定义的地方
            # workDoneProgress=True → 支持进度提示（大项目分析时显示进度条）
            'definitionProvider': {
                'workDoneProgress': True
            },
            # 跳转到声明（declaration 和 definition 在 C/C++ 里区分，Python 里通常一样）
            'declarationProvider': {
                'workDoneProgress': True
            },
            # 跳转到类型定义：跳到变量"类型"的定义处（如变量是 User 类型，跳到 class User）
            'typeDefinitionProvider': {
                'workDoneProgress': True
            },
            # 查找所有引用：这个函数/变量在哪些地方被用到
            'referencesProvider': {
                'workDoneProgress': True
            },
            # 文档大纲：列出当前文件里所有函数/类/变量（IDE 左侧的结构树）
            'documentSymbolProvider': {
                'workDoneProgress': True
            },
            # 工作区符号搜索：跨整个项目搜函数/类名（Ctrl+T 全局搜索）
            'workspaceSymbolProvider': {
                'workDoneProgress': True
            },
            # 悬浮文档：鼠标停在函数名上，显示类型签名和 docstring
            'hoverProvider': {
                'workDoneProgress': True
            },
            # 高亮同名符号：光标停在变量上，文件里所有同名处一起高亮
            'documentHighlightProvider': {
                'workDoneProgress': True
            },
            # 重命名：改一个变量名，所有引用处一起改
            'renameProvider': {
                'prepareProvider': True,           # 重命名前先校验光标位置能不能改
                'workDoneProgress': True
            },
            # 自动补全：核心功能
            'completionProvider': {
                # 输入这些字符时自动弹出补全（. 后面补方法，[ 后面补 key 等）
                'triggerCharacters': ['.', '[', '"', "'"],
                'resolveProvider': True,           # 支持"补全项详情懒加载"（选中才查文档，省性能）
                'workDoneProgress': True,
                'completionItem': {
                    'labelDetailsSupport': True    # 补全项支持显示额外详情（如参数签名）
                }
            },
            # 函数签名提示：输入 ( 后显示参数列表，提示第几个参数
            'signatureHelpProvider': {
                'triggerCharacters': ['(', ',', ')'],  # 这些字符触发签名提示
                'workDoneProgress': True
            },
            # 快速修复：波浪线处按灯泡图标，提供修复建议
            'codeActionProvider': {
                # 支持的修复类型：quickfix=快速修复，organizeImports=整理导入
                'codeActionKinds': ['quickfix', 'source.organizeImports'],
                'workDoneProgress': True
            },
            # 执行命令：客户端可让服务器执行预定义命令（commands 为空表示没有）
            'executeCommandProvider': {
                'commands': [],
                'workDoneProgress': True
            },
            # 调用层级：查看某函数被谁调用、又调用了谁（调用树）
            'callHierarchyProvider': True,
            # 工作区（多文件夹项目）相关能力
            'workspace': {
                'workspaceFolders': {
                    'supported': True,             # 支持多根文件夹的工作区
                    'changeNotifications': True    # 文件夹增删时会收到通知
                }
            }
        }
    }
}


# ──────────────────────────────────────────
# publishDiagnostics 推送示例（05_lsp_init.py 的诊断结果参考）
# ──────────────────────────────────────────
# ── Pyright 分析完主动推送的诊断结果，编辑器画红色波浪线就靠它 ──
# 注意：line / character 都从 0 开始，转人类习惯要 +1
DIAGNOSTICS_PUSH = {
    'method': 'textDocument/publishDiagnostics',  # 诊断推送（服务器主动发，不是回复某个请求）
    'params': {
        'uri': 'file:///demo.py',                 # 哪个文件的诊断（多文件时区分）
        'diagnostics': [{                          # 诊断列表，一个错误一项（这里只有 1 个）
            # range = 波浪线画在哪：第0行第9列 到 第0行第16列，正好框住 "hello"
            'range': {'start': {'line': 0, 'character': 9},
                      'end': {'line': 0, 'character': 16}},
            # message = 鼠标悬停在波浪线上显示的错误文字
            'message': 'Type "Literal[\'hello\']" is not assignable to declared type "int"',
            'severity': 1,                         # 严重级别：1=Error红 2=Warning黄 3=Info蓝 4=Hint灰
            'code': 'reportAssignmentType',        # 规则名，点它能跳到规则文档
            'source': 'Pyright',                   # 谁报的错（可能有多个检查器同时工作）
        }]
    }}
# ↑ 编辑器拿到后：按 range 画线、按 severity 选颜色、悬停显示 message
