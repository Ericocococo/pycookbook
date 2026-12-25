"""工具链探测与配置：MSVC / MinGW 的路径、环境变量与 CMake 参数。

内部模块，不直接运行；路径约定与 cppcookbook 一致。
"""
import shutil
import subprocess
from pathlib import Path

# ── 公共路径 ──────────────────────────────────────────────────────────────────
PYTHON = r"D:\ProgramData\anaconda3\envs\quant312\python.exe"

# ── MSVC 工具链路径（VS 自带 CMake / Ninja）──────────────────────────────────
MSVC_CMAKE = r"D:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
MSVC_NINJA = r"D:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja\ninja.exe"
VCVARS     = r"D:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat"
MSVC_CXX   = r"D:\Program Files\Microsoft Visual Studio\18\Community\VC\Tools\MSVC\14.51.36231\bin\Hostx64\x64\cl.exe"
MSVC_LD    = r"D:\Program Files\Microsoft Visual Studio\18\Community\VC\Tools\MSVC\14.51.36231\bin\Hostx64\x64\link.exe"

# ── MinGW 工具链路径（CLion 内置 CMake / Ninja，g++ 按候选路径检测）────────────
MINGW_CMAKE = r"D:\ProgramData\JetBrains\CLion20260101\bin\cmake\win\x64\bin\cmake.exe"
MINGW_NINJA = r"D:\ProgramData\JetBrains\CLion20260101\bin\ninja\win\x64\ninja.exe"
_MINGW_CXX_CANDIDATES = [
    r"D:\ProgramData\JetBrains\CLion20260101\bin\mingw\bin\g++.exe",  # CLion 内置
]


# ── 工具链实现 ────────────────────────────────────────────────────────────────

def _msvc_env() -> dict | None:
    """通过 vcvarsall.bat amd64 获取 MSVC 完整环境变量字典。"""
    if not Path(VCVARS).exists():
        return None
    r = subprocess.run(
        f'"{VCVARS}" amd64 && set',
        shell=True, capture_output=True, text=True,
    )
    env: dict[str, str] = {}
    for line in r.stdout.splitlines():
        if "=" in line:
            k, _, v = line.partition("=")
            env[k.strip()] = v.strip()
    return env if env else None


def _find_mingw_cxx() -> str | None:
    """在候选路径列表里找 g++，找不到再查 PATH。"""
    for p in _MINGW_CXX_CANDIDATES:
        if Path(p).exists():
            return p
    return shutil.which("g++")


def _msvc_available() -> bool:
    return Path(VCVARS).exists()


def _mingw_available() -> bool:
    return _find_mingw_cxx() is not None


# ── 工具链配置 ────────────────────────────────────────────────────────────────

def _resolve_toolchain(toolchain: str) -> dict | None:
    """返回工具链配置字典，找不到返回 None。"""
    if toolchain == "auto":
        if _msvc_available():
            return _make_msvc()
        if _mingw_available():
            return _make_mingw()
        return None
    if toolchain == "msvc":
        return _make_msvc() if _msvc_available() else None
    if toolchain == "mingw":
        return _make_mingw() if _mingw_available() else None
    raise ValueError(f"未知工具链: {toolchain!r}，可选 'auto' / 'msvc' / 'mingw'")


def _make_msvc() -> dict | None:
    """构建 MSVC 工具链配置（使用 CLion 内置 CMake / Ninja）。"""
    env = _msvc_env()
    if env is None:
        print("[警告] 无法从 vcvarsall.bat 获取 MSVC 环境变量")
        return None

    def configure_cmd(project_dir: Path) -> list:
        cmd = [
            MSVC_CMAKE, str(project_dir),
            f"-DCMAKE_MAKE_PROGRAM={MSVC_NINJA}",
            "-G", "Ninja",
            "-DCMAKE_BUILD_TYPE=Release",
            "-DCMAKE_CXX_COMPILER=cl.exe",
        ]
        # link.exe 可能被 MinGW 覆盖时显式指定，防止编译器/链接器混用
        if Path(MSVC_LD).exists():
            cmd.append(f"-DCMAKE_LINKER={MSVC_LD}")
        return cmd

    return {"name": "MSVC", "cmake": MSVC_CMAKE, "env": env, "configure_cmd": configure_cmd}


def _make_mingw() -> dict | None:
    """构建 MinGW 工具链配置（CMake/Ninja 用 CLion 内置，编译器用 g++）。"""
    cxx = _find_mingw_cxx()
    if cxx is None:
        return None

    def configure_cmd(project_dir: Path) -> list:
        return [
            MINGW_CMAKE, str(project_dir),
            f"-DCMAKE_MAKE_PROGRAM={MINGW_NINJA}",
            "-G", "Ninja",
            "-DCMAKE_BUILD_TYPE=Release",
            f"-DCMAKE_CXX_COMPILER={cxx}",
        ]

    mingw_bin = str(Path(cxx).parent)   # g++ 所在的 bin 目录，含运行时 DLL
    return {
        "name": f"MinGW ({cxx})",
        "cmake": MINGW_CMAKE,
        "env": None,
        "configure_cmd": configure_cmd,
        "runtime_bin": mingw_bin,       # import .pyd 前需要加入 PATH，否则找不到 MinGW 运行时 DLL
    }
