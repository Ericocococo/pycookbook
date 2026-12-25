# 01_basic —— pybind11 函数绑定基础

函数绑定示例：`m.def`、关键字参数、重载、lambda、模块属性与 `return_value_policy`，C++17 + Python 3.12。上级说明见 [pybind11 README](../README.md)。

| 文件 | 内容 |
|------|------|
| [src/pb_basic.cpp](src/pb_basic.cpp) | C++ 绑定源码：普通函数、默认参数、`overload_cast` 重载、lambda、`m.attr` 常量、`return_value_policy` |
| [demo.py](demo.py) | Python 演示入口：首次运行自动编译扩展并输出各项示例结果 |
| [CMakeLists.txt](CMakeLists.txt) | 独立 CMake 工程，生成扩展模块 `pb_basic` |

## 运行

```bash
cd 06_extending/02_native_ext/01_pybind11/01_basic
python demo.py
```

> `demo.py` 当前固定使用 `msvc` 工具链，由 [_cmake_build.py](../_cmake_build.py) 编译；首次运行自动触发 CMake 编译，产物在 `build/`，也可按 [pybind11 README](../README.md) 手动构建或用 CLion 打开。依赖 `pybind11` 及 MSVC/MinGW 工具链；命令沿用上级说明，未在本机重新实测。
