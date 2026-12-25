"""定位并启动 pyright-langserver

内部模块，不单独运行；02/03 两种桥接方案共用。
"""

import shutil
import subprocess
import sys

# ──────────────────────────────────────────
# 定位 pyright-langserver
# ──────────────────────────────────────────
def _find_langserver() -> str:
    """定位 pyright-langserver 可执行文件"""
    path = shutil.which("pyright-langserver")
    if path:
        return path
    print("错误：找不到 pyright-langserver，请先安装：npm install -g pyright")
    sys.exit(1)


_LANGSERVER = _find_langserver()


def start_pyright() -> subprocess.Popen:
    """启动一个 pyright-langserver 子进程（stdio 管道通信，stderr 丢弃）"""
    return subprocess.Popen(
        [_LANGSERVER, "--stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
