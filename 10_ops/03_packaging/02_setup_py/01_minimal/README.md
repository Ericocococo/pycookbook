# 01_minimal —— 最小 setup.py 配方

最小 `setup()` 调用示例，列出 name/version/python_requires/install_requires 等核心参数。上级说明见 [02_setup_py README](../README.md)。

| 文件 | 内容 |
|------|------|
| [setup.py](setup.py) | `setup()` 核心字段：基础信息、`find_packages(where="src")`、`install_requires`、`extras_require` |
| [Makefile](Makefile) | 封装 `install` / `install-dev` / `build` / `clean` 目标 |

## 安装与构建

```bash
cd 10_ops/03_packaging/02_setup_py/01_minimal
pip install -e .             # 开发模式安装（等价 make install）
pip install -e ".[dev]"      # 附带 dev 依赖（等价 make install-dev）
python -m build              # 生成 dist/（等价 make build）
```

> 本目录只放构建配置，未提供 `src/mypkg` 包源码；实际安装或打包前需按 src-layout 补齐。命令沿用 [02_setup_py README](../README.md)，未在本机实测。
