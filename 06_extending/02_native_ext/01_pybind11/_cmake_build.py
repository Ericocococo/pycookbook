r"""共享 CMake 编译辅助工具 —— 供各 demo.py import，不直接运行。

支持两套工具链，各用自己的 CMake / Ninja：
  MSVC   cl.exe + link.exe，CMake/Ninja 用 Visual Studio 自带版本
  MinGW  g++，CMake/Ninja 用 CLion 内置版本

工具链路径（与 cppcookbook 一致）：
  VS cmake  D:/Program Files/Microsoft Visual Studio/18/Community/Common7/IDE/...
  VS ninja  D:/Program Files/Microsoft Visual Studio/18/Community/Common7/IDE/...
  MSVC cl   D:/Program Files/Microsoft Visual Studio/18/Community/VC/Tools/...
  CLion cmake D:/ProgramData/JetBrains/CLion20260101/bin/cmake/...
  CLion ninja D:/ProgramData/JetBrains/CLion20260101/bin/ninja/...
  Python 3.12 D:/ProgramData/anaconda3/envs/quant312/python.exe

[configure] D:\ProgramData\JetBrains\CLion20260101\bin\cmake\win\x64\bin\cmake.exe D:\workspace\pycharm_workspace\d\pycookbook\06_extending\02_native_ext\01_pybind11\01_basic -DCMAKE_MAKE_PROGRAM=D:\ProgramData\JetBrains\CLion20260101\bin\ninja\win\x64\ninja.exe -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=D:\ProgramData\JetBrains\CLion20260101\bin\mingw\bin\g++.exe
    [build] D:\ProgramData\JetBrains\CLion20260101\bin\cmake\win\x64\bin\cmake.exe --build .

[configure] "D:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe" D:\workspace\pycharm_workspace\d\pycookbook\06_extending\02_native_ext\01_pybind11\01_basic "-DCMAKE_MAKE_PROGRAM=D:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja\ninja.exe" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=cl.exe "-DCMAKE_LINKER=D:\Program Files\Microsoft Visual Studio\18\Community\VC\Tools\MSVC\14.51.36231\bin\Hostx64\x64\link.exe"
    [build] "D:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe" --build .

"""
# 对外入口：各 demo.py 只依赖 build_and_import；具体实现拆在同目录内部模块：
#   _toolchains.py  工具链路径 / 探测 / CMake 参数
#   _build_core.py  CMake 编译与 .pyd 加载
# 这里统一转出原有模块级名称，保持 import 兼容；内部模块不直接运行。
from _build_core import _inject, _inject_path, build_and_import
from _toolchains import (
    MINGW_CMAKE,
    MINGW_NINJA,
    MSVC_CMAKE,
    MSVC_CXX,
    MSVC_LD,
    MSVC_NINJA,
    PYTHON,
    VCVARS,
    _MINGW_CXX_CANDIDATES,
    _find_mingw_cxx,
    _make_mingw,
    _make_msvc,
    _mingw_available,
    _msvc_available,
    _msvc_env,
    _resolve_toolchain,
)

__all__ = [
    "PYTHON",
    "MSVC_CMAKE",
    "MSVC_NINJA",
    "VCVARS",
    "MSVC_CXX",
    "MSVC_LD",
    "MINGW_CMAKE",
    "MINGW_NINJA",
    "_MINGW_CXX_CANDIDATES",
    "_msvc_env",
    "_find_mingw_cxx",
    "_msvc_available",
    "_mingw_available",
    "build_and_import",
    "_resolve_toolchain",
    "_make_msvc",
    "_make_mingw",
    "_inject",
    "_inject_path",
]
