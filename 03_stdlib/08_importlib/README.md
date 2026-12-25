# importlib —— 动态导入与包工具

| 文件 | 内容 |
|------|------|
| [01_import_module.py](01_import_module.py) | 入口 · `import_module` 动态导入 / `reload` 热重载 / 与 `__import__` 对比 |
| [import_basics.py](import_basics.py) | 阶段模块（可单独运行）· import_module 基础 / 相对导入 / reload 热重载 |
| [import_plugins.py](import_plugins.py) | 阶段模块（可单独运行）· 与 `__import__` 对比 / 插件加载器 |
| [02_util.py](02_util.py) | 入口 · `find_spec` 检查模块是否存在 / `spec_from_file_location` 从任意路径加载 .py |
| [util_find_load.py](util_find_load.py) | 阶段模块（可单独运行）· find_spec 检查模块 / 从路径加载 .py |
| [util_plugins.py](util_plugins.py) | 阶段模块（可单独运行）· 注册 sys.modules / 插件目录扫描 |
| [03_metadata.py](03_metadata.py) | 入口 · `importlib.metadata`：读取已安装包的版本 / 依赖 / 入口点 |
| [metadata_info.py](metadata_info.py) | 阶段模块（可单独运行）· version / metadata / requires |
| [metadata_discovery.py](metadata_discovery.py) | 阶段模块（可单独运行）· packages_distributions / entry_points / packages |
| [04_resources.py](04_resources.py) | 入口 · `importlib.resources`：读取包内嵌资源文件（数据文件 / 文本 / 二进制） |
| [resources_files.py](resources_files.py) | 阶段模块（可单独运行）· files() / 读取文本 / 读取二进制 |
| [resources_advanced.py](resources_advanced.py) | 阶段模块（可单独运行）· iterdir / as_file / 与 `__file__` 拼路径对比 |

## 运行

标准库，无需安装，Python 3.12。在本目录执行：

```bash
# 入口：按顺序运行全部 demo
python 01_import_module.py
python 02_util.py
python 03_metadata.py
python 04_resources.py

# 阶段模块：可单独运行，按学习顺序
python import_basics.py
python import_plugins.py
python util_find_load.py
python util_plugins.py
python metadata_info.py
python metadata_discovery.py
python resources_files.py
python resources_advanced.py
```

`02_util.py` / `util_find_load.py` / `util_plugins.py` 会在本目录创建临时 `_tmp_plugin.py`、`_tmp_registered.py`、`_tmp_plugins/` 并在 `finally` 中清理。

`04_resources.py` / `resources_files.py` / `resources_advanced.py` 依赖 `_demo_pkg/data/` 下的 `config.json`、`words.txt`；当前仓库未包含该目录（被 `.gitignore` 的 `data/` 规则忽略），缺失时资源模块会在 ② 读取文本或 ④ 列出目录处报 `FileNotFoundError`。

### import_basics.py

运行：`python import_basics.py`

内容：importlib ①–③ —— import_module 基础动态导入、相对导入 package 参数、reload 热重载。

预期输出：json `dumps` 结果 `{"a": 1}`、`os.path.sep`、批量导入 `['json', 'os', 'sys']`；相对/绝对导入拿到同一对象；reload 前后 json 模块 id 相同、`from json import dumps` 旧引用仍可调用。

### import_plugins.py

运行：`python import_plugins.py`

内容：importlib ④–⑤ —— 与 `__import__` 行为对比、按配置列表加载插件。

预期输出：`__import__('os.path')` 返回顶层 `os` 模块，`import_module('os.path')` 返回 `ntpath`；插件加载器成功加载 json / base64 / hashlib，输出 `json 插件调用结果: {"plugin": "loaded"}`。

### util_find_load.py

运行：`python util_find_load.py`

内容：importlib.util ①–② —— find_spec 检查模块与从任意路径加载 .py。

预期输出：json 的 ModuleSpec 与文件位置、缺失模块返回 None，以及 numpy / requests / pip / setuptools 是否已安装；临时插件加载后输出 `PLUGIN_NAME: demo_plugin`、`VERSION: (1, 0, 0)`、`greet('world'): Hello from demo_plugin, world!`。

### util_plugins.py

运行：`python util_plugins.py`

内容：importlib.util ③–④ —— 注册模块到 sys.modules、扫描目录加载并执行所有插件。

预期输出：注册模块经 import_module 取回同一对象，输出 `registered module`、`VALUE: 42`；扫描临时插件目录加载 插件A / 插件B / 插件C，依次执行输出 `A 执行了`、`B 执行了`、`C 执行了`。

### metadata_info.py

运行：`python metadata_info.py`

内容：importlib.metadata ①–③ —— version 版本号、metadata 完整字段、requires 依赖列表。

预期输出：pip / setuptools 版本与 pip 主版本兼容判断；pip 的 Name / Version / Summary / Author-email / Requires-Python；pip 无依赖，setuptools 列出前 5 条依赖与总数。

### metadata_discovery.py

运行：`python metadata_discovery.py`

内容：importlib.metadata ④–⑥ —— packages_distributions 模块名反查、entry_points CLI 入口点、distributions 全量包列表。

预期输出：PIL→pillow、bs4→beautifulsoup4 等反查结果与前 8 条模块名≠包名映射；console_scripts 总数 / 前 8 个命令及 `ep.load()` 加载结果；已安装包总数与按名称排序的前 10 个包及版本。

### resources_files.py

运行：`python resources_files.py`

内容：importlib.resources ①–③ —— files() 获取资源路径、读取文本文件、读取二进制文件。

预期输出（需 `_demo_pkg/data/` 资源文件）：`_demo_pkg` 根路径与 config.json 路径对象；words.txt 逐行内容与 config.json 解析结果；config.json 字节数与前 20 字节。缺少 `words.txt` 时 ① 正常输出、② 报 FileNotFoundError。

### resources_advanced.py

运行：`python resources_advanced.py`

内容：importlib.resources ④–⑥ —— 列出资源目录、as_file 导出临时路径、与 `__file__` 拼路径对比。

预期输出（需 `_demo_pkg/data/` 资源文件）：data/ 目录条目列表；as_file 得到的临时路径、文件存在与解析结果；`__file__` 方式路径与 importlib.resources 读取长度。缺少 data/ 目录时 ④ 报 FileNotFoundError。

## 核心概念

| 术语 | 含义 |
|------|------|
| **模块规格（ModuleSpec）** | 描述如何找到并加载一个模块的元数据对象（路径、loader 等） |
| **loader** | 实际执行加载（读取文件、编译、执行）的对象，挂在 ModuleSpec 上 |
| **sys.modules** | 已导入模块的缓存字典，`import` 时先查这里；`reload` 会绕过缓存 |
| **入口点（entry_points）** | 包在安装时注册的钩子，让其他工具发现并调用它（如 CLI 命令、插件） |

## 适用

- 运行时根据配置/用户输入动态导入模块（插件系统）
- 检查某个模块或第三方包是否已安装
- 从任意路径加载 .py 文件（不放入 sys.path）
- 读取已安装包的版本号、依赖列表
- 访问打包进 wheel 的数据文件（不依赖 `__file__` 路径拼接）

## 不适用

- 普通的静态导入 → 直接 `import`
- 自定义 import 机制（finder / loader）→ `importlib.abc`（底层 API，极少用）

## 核心速查

```python
import importlib
import importlib.util
import importlib.metadata

# 动态导入（等价于 import json）
json = importlib.import_module("json")

# 检查模块是否存在（不导入）
spec = importlib.util.find_spec("numpy")
print("numpy 已安装:", spec is not None)

# 从任意路径加载 .py 文件
spec = importlib.util.spec_from_file_location("mymod", "/path/to/plugin.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# 查询已安装包版本
print(importlib.metadata.version("pip"))
```
