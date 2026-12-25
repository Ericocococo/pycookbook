# 03_inheritance —— pybind11 继承与虚函数

继承与虚函数示例：Trampoline 类、`PYBIND11_OVERRIDE` 宏、多态调用与 `py::keep_alive`，C++17 + Python 3.12。上级说明见 [pybind11 README](../README.md)。

| 文件 | 内容 |
|------|------|
| [src/pb_inherit.cpp](src/pb_inherit.cpp) | `Animal` 抽象基类、`PyAnimal` Trampoline 类、`Dog`/`Cat` 子类、`Shelter` 的 `keep_alive` 生命周期管理 |
| [demo.py](demo.py) | Python 演示入口：首次运行自动编译扩展并输出各项示例结果 |
| [CMakeLists.txt](CMakeLists.txt) | 独立 CMake 工程，生成扩展模块 `pb_inherit` |

## 运行

```bash
cd 06_extending/02_native_ext/01_pybind11/03_inheritance
python demo.py
```

> `demo.py` 调用 `build_and_import(HERE, "pb_inherit")`，由 [_cmake_build.py](../_cmake_build.py) 自动选择工具链（优先 MSVC，其次 MinGW）；首次运行自动触发 CMake 编译，产物在 `build/`，也可按 [pybind11 README](../README.md) 手动构建或用 CLion 打开。依赖 `pybind11` 及 MSVC/MinGW 工具链；命令沿用上级说明，未在本机重新实测。
