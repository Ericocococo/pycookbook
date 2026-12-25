# 01_c_extension —— 原生 C 扩展（setuptools Extension）

用 `Extension` 构建 C 扩展：`mypkg._speedups` 含 numpy 头文件与 `-O3`，Linux 下追加 `mypkg._epoll`。上级说明见 [03_extensions README](../README.md)。

| 文件 | 内容 |
|------|------|
| [setup.py](setup.py) | `Extension` 配置：C 源文件、`include_dirs`（numpy 可选）、条件编译与 `ext_modules` |
| [Makefile](Makefile) | 封装 `install` / `ext` / `build` / `clean` 目标 |

## 构建

```bash
cd 10_ops/03_packaging/02_setup_py/03_extensions/01_c_extension
pip install -e .                       # 自动编译扩展并安装
python setup.py build_ext --inplace    # 原地编译（等价 make ext）
```

> 本目录只含构建配置，`setup.py` 引用的 `src/mypkg/_speedups.c`、`include/` 未提供；`-O3` 与 `libraries=["m"]` 为 GCC/Clang 写法，MSVC 需相应调整。命令沿用 [03_extensions README](../README.md)，未在本机实测。
