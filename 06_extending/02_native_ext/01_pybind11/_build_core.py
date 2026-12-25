"""CMake + Ninja 构建流程：编译扩展并加载为 Python 模块。

内部模块，不直接运行；对外入口为同目录 _cmake_build.py 的 build_and_import。
"""
import importlib
import os
import subprocess
import sys
from pathlib import Path

from _toolchains import _resolve_toolchain

# ── 核心构建函数 ──────────────────────────────────────────────────────────────

def build_and_import(project_dir: Path,module_name: str,toolchain: str = "auto",):
    """用 CMake + Ninja 编译 pybind11 扩展，注入 sys.path 后返回模块对象。

    project_dir : CMakeLists.txt 所在目录（各配方子文件夹）
    module_name : PYBIND11_MODULE 里声明的模块名（如 "pb_basic"）
    toolchain   : "auto"（默认，优先 MSVC）/ "msvc" / "mingw"
    返回         : 模块对象；编译失败时返回 None 并打印错误。
    """
    # 解析工具链
    tc = _resolve_toolchain(toolchain)
    if tc is None:
        print(f"  [跳过] 找不到可用工具链（toolchain={toolchain!r}）")
        return None

    build_dir = project_dir / "build"
    build_dir.mkdir(exist_ok=True)

    # 已有产物 → 直接 import
    existing = (list(build_dir.rglob(f"{module_name}*.pyd")) +
                list(build_dir.rglob(f"{module_name}*.so")))
    if existing:
        # ① 把 .pyd 所在目录加入 sys.path，import_module 才能按名称找到它
        _inject(existing[0].parent)
        # ② MinGW 编译的 .pyd 依赖 libgcc / libstdc++ 等运行时 DLL，
        #    必须把 MinGW bin 目录加入 PATH，Windows 才能在 import 时找到这些 DLL
        _inject_path(tc.get("runtime_bin"))
        # ③ 清除旧缓存：不 pop 的话 import_module 直接返回缓存，不会读取新 .pyd
        sys.modules.pop(module_name, None)
        try:
            # ④ 从磁盘加载最新的 .pyd，填入 sys.modules 并返回
            return importlib.import_module(module_name)
        except ImportError:
            pass  # 产物文件损坏或 ABI 不匹配，跌落到重新编译流程

    print(f"[CMake] 编译 {module_name} （工具链: {tc['name']}）...")

    def _run(cmd: list, label: str) -> bool:
        print(f"  [{label}] " + " ".join(f'"{c}"' if " " in c else c for c in cmd))
        r = subprocess.run(
            cmd, cwd=str(build_dir),
            env=tc.get("env"),          # MSVC 需要环境变量；MinGW 传 None 继承当前
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            print(f"  [{label} 失败]\n{r.stderr[-2000:]}")
            return False
        return True

    # Configure
    if not _run(tc["configure_cmd"](project_dir), "configure"):
        return None

    # Build
    if not _run([tc["cmake"], "--build", "."], "build"):
        return None

    existing = (list(build_dir.rglob(f"{module_name}*.pyd")) +
                list(build_dir.rglob(f"{module_name}*.so")))
    if not existing:
        print(f"  [错误] 编译成功但找不到 {module_name}*.pyd / *.so")
        return None

    # 同上：inject sys.path → inject MinGW 运行时 PATH → 清缓存 → 加载新 .pyd
    _inject(existing[0].parent)
    _inject_path(tc.get("runtime_bin"))
    sys.modules.pop(module_name, None)
    return importlib.import_module(module_name)


# ── 内部工具 ──────────────────────────────────────────────────────────────────

def _inject(path: Path) -> None:
    """把目录加入 sys.path，让 import_module 能按名称找到 .pyd。"""
    s = str(path)
    if s not in sys.path:
        sys.path.insert(0, s)


def _inject_path(directory: str | None) -> None:
    """把 MinGW bin 目录注册为 DLL 搜索目录。

    MinGW 编译的 .pyd 依赖 libgcc_s_seh-1.dll / libstdc++-6.dll 等运行时，
    这些 DLL 在 MinGW bin 目录里。

    Python 3.8+ 在 Windows 上收紧了 DLL 搜索规则，修改 PATH 环境变量已不够，
    必须用 os.add_dll_directory() 显式注册，Windows 才能在 import 时找到这些 DLL。
    """
    if directory is None or not hasattr(os, "add_dll_directory"):
        return
    if Path(directory).exists():
        os.add_dll_directory(directory)
