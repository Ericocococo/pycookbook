# 03_cffi_ctypes —— 直接调用动态库（ctypes / CFFI）

不写扩展，直接用标准库 `ctypes` 与 `cffi` 调用动态库，演示调用数学库与 `ctypes.Structure`。上级说明见 [03_extensions README](../README.md)。

| 文件 | 内容 |
|------|------|
| [demo.py](demo.py) | `ctypes` 调 `libm` 的 `sin`、CFFI 声明并调用 `sin`/`cos`、`ctypes.Structure` 结构体 `Point` |

## 运行

```bash
cd 10_ops/03_packaging/02_setup_py/03_extensions/03_cffi_ctypes
python demo.py
```

> 可选依赖：`pip install cffi`（未安装时 CFFI 分支自动跳过并提示）；脚本面向 POSIX 系统数学库 `libm` 编写，本机为 Windows，运行结果未实测，可能找不到可用的 `libm`。
