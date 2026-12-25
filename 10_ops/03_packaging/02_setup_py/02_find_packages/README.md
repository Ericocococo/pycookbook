# 02_find_packages —— 包自动发现

演示 `find_packages` 自动发现包与排除规则，注释中给出 `find_namespace_packages` 命名空间包写法。上级说明见 [02_setup_py README](../README.md)。

| 文件 | 内容 |
|------|------|
| [setup.py](setup.py) | `find_packages(where="src", exclude=["tests*", "*._internal*"])`；注释保留命名空间包写法 |
| [Makefile](Makefile) | 封装 `install` / `build` / `clean` 目标 |

## 安装与构建

```bash
cd 10_ops/03_packaging/02_setup_py/02_find_packages
pip install -e .     # 等价 make install
python -m build      # 生成 dist/（等价 make build）
```

> 本目录只放构建配置，未提供 `src/` 下的包源码；实际安装或打包前需按示例补齐目录结构。命令沿用 [02_setup_py README](../README.md)，未在本机实测。
