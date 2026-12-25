"""工作区路径与 session URI 映射 —— 让 Pyright 能找到 interface 包

内部模块，不单独运行；由 pyright_manager.py、message_router.py、bridge_server.py 调用。
"""

from pathlib import Path
from urllib.parse import unquote

_DIR = Path(__file__).resolve().parent
_dir_posix = _DIR.as_posix()
if len(_dir_posix) >= 2 and _dir_posix[1] == ':':
    # Windows: 盘符统一小写，与 Pyright 输出一致（D:/ → d:/）
    _dir_posix = _dir_posix[0].lower() + _dir_posix[1:]
    _WORKSPACE_URI = f"file:///{_dir_posix}"
else:
    # Linux/macOS: 路径已是 /home/... 格式
    _WORKSPACE_URI = f"file://{_dir_posix}"

# 前端统一用这个虚拟 URI，bridge 替换为每个 session 的真实 URI
_VIRTUAL_PREFIX = "file:///workspace/"


# ──────────────────────────────────────────
# URI 映射——前缀替换，前端传什么文件名都行
# ──────────────────────────────────────────
# 前端: file:///workspace/xxx.py → 后端: file:///真实路径/_s_{session}/xxx.py
# 磁盘上不建任何文件或目录，Pyright 在内存中分析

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
