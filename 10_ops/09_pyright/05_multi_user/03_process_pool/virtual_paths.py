"""工作区路径与 session URI 映射 —— 让 Pyright 能找到 interface 包

内部模块，不单独运行；由 pyright_worker.py 调用。
"""

from pathlib import Path
from urllib.parse import unquote

_DIR = Path(__file__).resolve().parent
_dir_posix = _DIR.as_posix()
if len(_dir_posix) >= 2 and _dir_posix[1] == ':':
    _dir_posix = _dir_posix[0].lower() + _dir_posix[1:]
    _WORKSPACE_URI = f"file:///{_dir_posix}"
else:
    _WORKSPACE_URI = f"file://{_dir_posix}"
_VIRTUAL_PREFIX = "file:///workspace/"


# ──────────────────────────────────────────
# URI 映射
# ──────────────────────────────────────────
def _real_prefix(session_id: str) -> str:
    return f"{_WORKSPACE_URI}/_s_{session_id}_"


def _extract_session(uri: str) -> str | None:
    uri = unquote(uri)
    marker = f"{_WORKSPACE_URI}/_s_"
    if not uri.startswith(marker):
        return None
    rest = uri[len(marker):]
    if len(rest) < 8:
        return None
    return rest[:8]


def _rewrite_to_real(text: str, session_id: str) -> str:
    return text.replace(_VIRTUAL_PREFIX, _real_prefix(session_id))


def _rewrite_to_virtual(text: str, session_id: str) -> str:
    real = _real_prefix(session_id)
    text = text.replace(real, _VIRTUAL_PREFIX)
    text = text.replace(real.replace(":", "%3A"), _VIRTUAL_PREFIX)
    return text
