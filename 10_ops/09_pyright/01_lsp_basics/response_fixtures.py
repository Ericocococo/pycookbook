"""⑧ 桥接演示的硬编码响应数据 —— 补全响应与诊断推送示例

内部模块，不单独运行；脚本运行时不直接使用，供阅读桥接响应结构时对照。
"""

# ──────────────────────────────────────────
# 补全响应示例（x. 的 78 个候选，含 Pyright 内部 data 字段）
# ──────────────────────────────────────────
COMPLETION_RESPONSE = {
    'jsonrpc': '2.0',
    'id': 99,
    'result': {
        'items': [
            {'label': '__doc__', 'kind': 6, 'sortText': '13.9999.__doc__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__doc__'}},
            {'label': '__module__', 'kind': 6, 'sortText': '13.9999.__module__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__module__'}},
            {'label': '__qualname__', 'kind': 6, 'sortText': '13.9999.__qualname__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__qualname__'}},
            {'label': '__new__', 'kind': 2, 'sortText': '13.9999.__new__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__new__'}},
            {'label': 'as_integer_ratio', 'kind': 2, 'sortText': '09.9999.as_integer_ratio', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'as_integer_ratio'}},
            {'label': 'real', 'kind': 10, 'sortText': '09.9999.real', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'real'}},
            {'label': 'imag', 'kind': 10, 'sortText': '09.9999.imag', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'imag'}},
            {'label': 'numerator', 'kind': 10, 'sortText': '09.9999.numerator', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'numerator'}},
            {'label': 'denominator', 'kind': 10, 'sortText': '09.9999.denominator', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'denominator'}},
            {'label': 'conjugate', 'kind': 2, 'sortText': '09.9999.conjugate', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'conjugate'}},
            {'label': 'bit_length', 'kind': 2, 'sortText': '09.9999.bit_length', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'bit_length'}},
            {'label': 'bit_count', 'kind': 2, 'sortText': '09.9999.bit_count', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'bit_count'}},
            {'label': 'to_bytes', 'kind': 2, 'sortText': '09.9999.to_bytes', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'to_bytes'}},
            {'label': 'from_bytes', 'kind': 2, 'sortText': '09.9999.from_bytes', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'from_bytes'}},
            {'label': 'is_integer', 'kind': 2, 'sortText': '09.9999.is_integer', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': 'is_integer'}},
            {'label': '__add__', 'kind': 2, 'sortText': '13.9999.__add__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__add__'}},
            {'label': '__sub__', 'kind': 2, 'sortText': '13.9999.__sub__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__sub__'}},
            {'label': '__mul__', 'kind': 2, 'sortText': '13.9999.__mul__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__mul__'}},
            {'label': '__floordiv__', 'kind': 2, 'sortText': '13.9999.__floordiv__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__floordiv__'}},
            {'label': '__truediv__', 'kind': 2, 'sortText': '13.9999.__truediv__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__truediv__'}},
            {'label': '__mod__', 'kind': 2, 'sortText': '13.9999.__mod__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__mod__'}},
            {'label': '__divmod__', 'kind': 2, 'sortText': '13.9999.__divmod__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__divmod__'}},
            {'label': '__radd__', 'kind': 2, 'sortText': '13.9999.__radd__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__radd__'}},
            {'label': '__rsub__', 'kind': 2, 'sortText': '13.9999.__rsub__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rsub__'}},
            {'label': '__rmul__', 'kind': 2, 'sortText': '13.9999.__rmul__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rmul__'}},
            {'label': '__rfloordiv__', 'kind': 2, 'sortText': '13.9999.__rfloordiv__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rfloordiv__'}},
            {'label': '__rtruediv__', 'kind': 2, 'sortText': '13.9999.__rtruediv__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rtruediv__'}},
            {'label': '__rmod__', 'kind': 2, 'sortText': '13.9999.__rmod__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rmod__'}},
            {'label': '__rdivmod__', 'kind': 2, 'sortText': '13.9999.__rdivmod__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rdivmod__'}},
            {'label': '__pow__', 'kind': 2, 'sortText': '13.9999.__pow__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__pow__'}},
            {'label': '__rpow__', 'kind': 2, 'sortText': '13.9999.__rpow__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rpow__'}},
            {'label': '__and__', 'kind': 2, 'sortText': '13.9999.__and__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__and__'}},
            {'label': '__or__', 'kind': 2, 'sortText': '13.9999.__or__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__or__'}},
            {'label': '__xor__', 'kind': 2, 'sortText': '13.9999.__xor__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__xor__'}},
            {'label': '__lshift__', 'kind': 2, 'sortText': '13.9999.__lshift__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__lshift__'}},
            {'label': '__rshift__', 'kind': 2, 'sortText': '13.9999.__rshift__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rshift__'}},
            {'label': '__rand__', 'kind': 2, 'sortText': '13.9999.__rand__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rand__'}},
            {'label': '__ror__', 'kind': 2, 'sortText': '13.9999.__ror__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__ror__'}},
            {'label': '__rxor__', 'kind': 2, 'sortText': '13.9999.__rxor__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rxor__'}},
            {'label': '__rlshift__', 'kind': 2, 'sortText': '13.9999.__rlshift__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rlshift__'}},
            {'label': '__rrshift__', 'kind': 2, 'sortText': '13.9999.__rrshift__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__rrshift__'}},
            {'label': '__neg__', 'kind': 2, 'sortText': '13.9999.__neg__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__neg__'}},
            {'label': '__pos__', 'kind': 2, 'sortText': '13.9999.__pos__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__pos__'}},
            {'label': '__invert__', 'kind': 2, 'sortText': '13.9999.__invert__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__invert__'}},
            {'label': '__trunc__', 'kind': 2, 'sortText': '13.9999.__trunc__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__trunc__'}},
            {'label': '__ceil__', 'kind': 2, 'sortText': '13.9999.__ceil__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__ceil__'}},
            {'label': '__floor__', 'kind': 2, 'sortText': '13.9999.__floor__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__floor__'}},
            {'label': '__round__', 'kind': 2, 'sortText': '13.9999.__round__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__round__'}},
            {'label': '__getnewargs__', 'kind': 2, 'sortText': '13.9999.__getnewargs__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__getnewargs__'}},
            {'label': '__eq__', 'kind': 2, 'sortText': '13.9999.__eq__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__eq__'}},
            {'label': '__ne__', 'kind': 2, 'sortText': '13.9999.__ne__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__ne__'}},
            {'label': '__lt__', 'kind': 2, 'sortText': '13.9999.__lt__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__lt__'}},
            {'label': '__le__', 'kind': 2, 'sortText': '13.9999.__le__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__le__'}},
            {'label': '__gt__', 'kind': 2, 'sortText': '13.9999.__gt__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__gt__'}},
            {'label': '__ge__', 'kind': 2, 'sortText': '13.9999.__ge__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__ge__'}},
            {'label': '__float__', 'kind': 2, 'sortText': '13.9999.__float__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__float__'}},
            {'label': '__int__', 'kind': 2, 'sortText': '13.9999.__int__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__int__'}},
            {'label': '__abs__', 'kind': 2, 'sortText': '13.9999.__abs__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__abs__'}},
            {'label': '__hash__', 'kind': 2, 'sortText': '13.9999.__hash__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__hash__'}},
            {'label': '__bool__', 'kind': 2, 'sortText': '13.9999.__bool__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__bool__'}},
            {'label': '__index__', 'kind': 2, 'sortText': '13.9999.__index__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__index__'}},
            {'label': '__format__', 'kind': 2, 'sortText': '13.9999.__format__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__format__'}},
            {'label': '__dict__', 'kind': 6, 'sortText': '13.9999.__dict__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__dict__'}},
            {'label': '__annotations__', 'kind': 6, 'sortText': '13.9999.__annotations__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__annotations__'}},
            {'label': '__class__', 'kind': 10, 'sortText': '13.9999.__class__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__class__'}},
            {'label': '__init__', 'kind': 2, 'sortText': '13.9999.__init__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__init__'}},
            {'label': '__setattr__', 'kind': 2, 'sortText': '13.9999.__setattr__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__setattr__'}},
            {'label': '__delattr__', 'kind': 2, 'sortText': '13.9999.__delattr__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__delattr__'}},
            {'label': '__str__', 'kind': 2, 'sortText': '13.9999.__str__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__str__'}},
            {'label': '__repr__', 'kind': 2, 'sortText': '13.9999.__repr__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__repr__'}},
            {'label': '__getattribute__', 'kind': 2, 'sortText': '13.9999.__getattribute__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__getattribute__'}},
            {'label': '__sizeof__', 'kind': 2, 'sortText': '13.9999.__sizeof__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__sizeof__'}},
            {'label': '__reduce__', 'kind': 2, 'sortText': '13.9999.__reduce__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__reduce__'}},
            {'label': '__reduce_ex__', 'kind': 2, 'sortText': '13.9999.__reduce_ex__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__reduce_ex__'}},
            {'label': '__getstate__', 'kind': 2, 'sortText': '13.9999.__getstate__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__getstate__'}},
            {'label': '__dir__', 'kind': 2, 'sortText': '13.9999.__dir__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__dir__'}},
            {'label': '__init_subclass__', 'kind': 2, 'sortText': '13.9999.__init_subclass__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__init_subclass__'}},
            {'label': '__subclasshook__', 'kind': 2, 'sortText': '13.9999.__subclasshook__', 'data': {'uri': 'file:///demo.py', 'position': {'line': 2, 'character': 2}, 'funcParensDisabled': True, 'symbolLabel': '__subclasshook__'}},
        ],
        'isIncomplete': True,
    },
}


# ──────────────────────────────────────────
# 诊断推送示例
# ──────────────────────────────────────────
# ── Pyright 推送的诊断结果示例（实际运行时收到的 diag_msg 就长这样）──
DIAGNOSTICS_RESPONSE = {
    'jsonrpc': '2.0',                                    # JSON-RPC 协议版本，固定 2.0
    'method': 'textDocument/publishDiagnostics',         # 方法名：诊断推送（服务端主动发，无 id）
    'params': {
        'uri': 'file:///demo.py',                        # 哪个文件的诊断（和 didOpen 的 uri 对应）
        'version': 1,                                    # 文档版本号（和 didOpen 的 version 对应）
        'diagnostics': [                                 # 诊断列表，一个错误一项
            {
                'range': {                               # 波浪线画在哪
                    'start': {'line': 2, 'character': 1},  # 第3行第2列（x. 的 . 处）
                    'end': {'line': 2, 'character': 2},    # 到第3行第3列
                },
                'message': 'Expected attribute name after "."',  # 错误描述：点号后面缺属性名
                'severity': 1,                           # 1=Error红 2=Warning黄 3=Info蓝 4=Hint灰
                'source': 'Pyright',                     # 谁报的错
            },
            {
                'range': {                               # 第二个错误的位置
                    'start': {'line': 1, 'character': 9},   # 第2行第10列（"hello" 的 " 处）
                    'end': {'line': 1, 'character': 16},    # 到第2行第17列（框住 "hello"）
                },
                'message': 'Type "Literal[\'hello\']" is not assignable to declared type "int"'  # 类型不匹配
                           '\n\xa0\xa0"Literal[\'hello\']" is not assignable to "int"',          # 详细说明（\xa0 是不换行空格，缩进用）
                'severity': 1,                           # Error
                'code': 'reportAssignmentType',          # 规则名，可在配置里开关
                'source': 'Pyright',
                'codeDescription': {                     # 规则文档链接，编辑器里可点击跳转
                    'href': 'https://github.com/microsoft/pyright/blob/main/docs/configuration.md#reportAssignmentType',
                },
            },
        ],
    },
}
