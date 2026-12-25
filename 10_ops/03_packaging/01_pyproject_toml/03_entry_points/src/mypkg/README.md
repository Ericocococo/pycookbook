# mypkg —— 命令行入口示例包源码

`03_entry_points` 的 src-layout 包源码，演示 `[project.scripts]` 控制台入口。上级说明见 [01_pyproject_toml README](../../../README.md)。

| 文件 | 内容 |
|------|------|
| [`__init__.py`](__init__.py) | 定义包版本号 `__version__ = "0.1.0"` |
| [cli.py](cli.py) | 命令行入口 `main()`（`mypkg --version`）与 `init_cmd()`（`mypkg-init`） |

## 安装与运行

```bash
cd 10_ops/03_packaging/01_pyproject_toml/03_entry_points
pip install -e .     # 等价 make install
mypkg --help         # 等价 make run
mypkg --version      # 输出 0.1.0
mypkg-init           # 打印“初始化项目...”
```

> 入口配置见 [pyproject.toml](../../pyproject.toml)，其中 `mypkg-gui` 与插件入口只作配置演示，未提供对应模块。命令沿用 [01_pyproject_toml README](../../../README.md)，未在本机实测。
