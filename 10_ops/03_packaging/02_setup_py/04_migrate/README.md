# 04_migrate —— setup.py 迁移到 pyproject.toml

同一份包配置的新旧写法并排对照：`setup.py` 与等价的 `pyproject.toml`（PEP 621）。上级说明见 [02_setup_py README](../README.md)。

| 文件 | 内容 |
|------|------|
| [setup.py](setup.py) | 旧写法：`setup()` + `find_packages` + `install_requires` + `extras_require` + `entry_points` |
| [pyproject.toml](pyproject.toml) | 等价现代写法：`[project]`、optional-dependencies、`[project.scripts]`、`tool.setuptools.packages.find` |

## 安装与构建

```bash
cd 10_ops/03_packaging/02_setup_py/04_migrate
pip install -e .     # 需先补齐 src/mypkg
python -m build      # 生成 dist/
```

> 本目录未提供 `src/mypkg` 源码，也未配 Makefile；两文件为等价配置对照，实际使用时保留其中一份即可。命令沿用 [02_setup_py README](../README.md)，未在本机实测。
