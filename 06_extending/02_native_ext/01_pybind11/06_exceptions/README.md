# 06_exceptions —— pybind11 异常互转

C++ 与 Python 异常互转示例：标准异常自动映射、自定义异常注册与 `error_already_set`，C++17 + Python 3.12。上级说明见 [pybind11 README](../README.md)。

| 文件 | 内容 |
|------|------|
| [src/pb_except.cpp](src/pb_except.cpp) | 标准异常映射表、`register_exception` 自定义异常与继承层次、`error_already_set`、主动抛出 Python 内置异常 |
| [demo.py](demo.py) | Python 演示入口：首次运行自动编译扩展并输出各项示例结果 |
| [CMakeLists.txt](CMakeLists.txt) | 独立 CMake 工程，生成扩展模块 `pb_except` |

## 运行

```bash
cd 06_extending/02_native_ext/01_pybind11/06_exceptions
python demo.py
```

> `demo.py` 调用 `build_and_import(HERE, "pb_except")`，由 [_cmake_build.py](../_cmake_build.py) 自动选择工具链（优先 MSVC，其次 MinGW）；首次运行自动触发 CMake 编译，产物在 `build/`，也可按 [pybind11 README](../README.md) 手动构建或用 CLion 打开。依赖 `pybind11` 及 MSVC/MinGW 工具链；命令沿用上级说明，未在本机重新实测。
