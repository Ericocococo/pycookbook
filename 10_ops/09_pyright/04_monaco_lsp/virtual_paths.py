"""工作区路径映射 —— 让 Pyright 能找到 interface 包

内部模块，不单独运行；02/03 两种桥接方案共用。

前端用虚拟 URI（file:///workspace/main.py），桥接层替换成磁盘真实路径再转发给 Pyright，
Pyright 响应回来再替换回虚拟路径。这样 Pyright 看到文件与 interface/ 同级，能正确解析 import。
"""

from pathlib import Path

_DIR = Path(__file__).resolve().parent
_WORKSPACE_URI = f"file:///{_DIR.as_posix()}"
_VIRTUAL_PREFIX = "file:///workspace/"
_REAL_PREFIX = _WORKSPACE_URI + "/"


def _rewrite_to_real(text: str) -> str:
    """前端虚拟路径 → 磁盘真实路径"""
    return text.replace(_VIRTUAL_PREFIX, _REAL_PREFIX)


def _rewrite_to_virtual(text: str) -> str:
    """磁盘真实路径 → 前端虚拟路径"""
    return text.replace(_REAL_PREFIX, _VIRTUAL_PREFIX)
