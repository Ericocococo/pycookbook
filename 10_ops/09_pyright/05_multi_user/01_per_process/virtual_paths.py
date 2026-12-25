"""工作区路径映射 —— 让 Pyright 能找到 interface 包

内部模块，不单独运行；由 bridge_server.py 调用。
"""

from pathlib import Path

# _DIR 指向本阶段目录（interface 包所在目录）
_DIR = Path(__file__).resolve().parent

# ──────────────────────────────────────────
# 工作区路径——让 Pyright 能找到 interface 包
# ──────────────────────────────────────────
_dir_posix = _DIR.as_posix()
if len(_dir_posix) >= 2 and _dir_posix[1] == ':':
    _dir_posix = _dir_posix[0].lower() + _dir_posix[1:]
    _WORKSPACE_URI = f"file:///{_dir_posix}"
else:
    _WORKSPACE_URI = f"file://{_dir_posix}"
_VIRTUAL_PREFIX = "file:///workspace/"
_REAL_PREFIX = _WORKSPACE_URI + "/"


def _rewrite_to_real(text: str) -> str:
    """前端虚拟路径 → 磁盘真实路径"""
    return text.replace(_VIRTUAL_PREFIX, _REAL_PREFIX)


def _rewrite_to_virtual(text: str) -> str:
    """磁盘真实路径 → 前端虚拟路径"""
    return text.replace(_REAL_PREFIX, _VIRTUAL_PREFIX)
