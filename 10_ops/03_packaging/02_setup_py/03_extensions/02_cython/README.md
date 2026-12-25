# 02_cython —— Cython 扩展

用 Cython 把 `.pyx` 编译为 C 扩展，启用 `language_level=3` 与 `annotate=True` 性能标注。上级说明见 [03_extensions README](../README.md)。

| 文件 | 内容 |
|------|------|
| [setup.py](setup.py) | `cythonize("src/mypkg/*.pyx", language_level=3, annotate=True)` 与 numpy 头文件 |
| [Makefile](Makefile) | 封装 `install` / `ext` / `annotate` / `build` / `clean` 目标 |

## 构建

```bash
cd 10_ops/03_packaging/02_setup_py/03_extensions/02_cython
pip install cython numpy
pip install -e .
python setup.py build_ext --inplace    # 等价 make ext
cython --annotate src/mypkg/*.pyx      # 生成 .html 性能标注（等价 make annotate）
```

> 本目录只含构建配置，`setup.py` 引用的 `src/mypkg/*.pyx` 未随目录提供，编译前需补齐；命令沿用 [03_extensions README](../README.md)，未在本机实测。
