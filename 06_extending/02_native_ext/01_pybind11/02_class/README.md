# 02_class —— pybind11 类绑定

`py::class_` 类绑定示例：构造、方法、属性、特殊方法、运算符、静态方法与 pickle，C++17 + Python 3.12。上级说明见 [pybind11 README](../README.md)。

| 文件 | 内容 |
|------|------|
| [src/pb_class.cpp](src/pb_class.cpp) | `Vector2D` 类绑定：`def_readwrite`/`def_property` 属性、`__repr__` 等特殊方法、`py::self` 运算符、`def_static`、pickle 序列化 |
| [demo.py](demo.py) | Python 演示入口：首次运行自动编译扩展并输出各项示例结果 |
| [CMakeLists.txt](CMakeLists.txt) | 独立 CMake 工程，生成扩展模块 `pb_class` |

## 运行

```bash
cd 06_extending/02_native_ext/01_pybind11/02_class
python demo.py
```

> `demo.py` 调用 `build_and_import(HERE, "pb_class")`，由 [_cmake_build.py](../_cmake_build.py) 自动选择工具链（优先 MSVC，其次 MinGW）；首次运行自动触发 CMake 编译，产物在 `build/`，也可按 [pybind11 README](../README.md) 手动构建或用 CLion 打开。依赖 `pybind11` 及 MSVC/MinGW 工具链；命令沿用上级说明，未在本机重新实测。
