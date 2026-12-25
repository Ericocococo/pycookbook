# 反射与自省（Reflection & Introspection）

Python 的反射能力让程序在运行时动态读取、修改、检查自身结构。

| 文件 | 内容 |
|------|------|
| [01_getattr_family.py](01_getattr_family.py) | `getattr/setattr/delattr/hasattr`：动态属性读写，核心四件套 |
| [getattr_basic.py](getattr_basic.py) | 阶段模块（可单独运行）：①-③ `getattr` / `setattr` / `delattr` |
| [getattr_usage.py](getattr_usage.py) | 阶段模块（可单独运行）：④-⑥ `hasattr`、命令分发器、字典转属性 |
| [02_introspection.py](02_introspection.py) | `vars/dir/callable/type/isinstance/issubclass`：对象自省工具 |
| [introspection_objects.py](introspection_objects.py) | 阶段模块（可单独运行）：①-② `vars()` / `dir()`，并提供共用示例类 `Animal` / `Dog` |
| [introspection_types.py](introspection_types.py) | 阶段模块（可单独运行）：③-⑤ `type` / `isinstance` / `issubclass` |
| [introspection_callable.py](introspection_callable.py) | 阶段模块（可单独运行）：⑥-⑦ `callable()`、接口合规性检查 |
| [03_magic_attrs.py](03_magic_attrs.py) | `__getattr__/__getattribute__/__setattr__/__delattr__`：自定义属性访问行为 |
| [magic_getattr.py](magic_getattr.py) | 阶段模块（可单独运行）：①-② `__getattr__` / `__getattribute__` |
| [magic_set_delattr.py](magic_set_delattr.py) | 阶段模块（可单独运行）：③-④ `__setattr__` / `__delattr__` |
| [magic_proxy.py](magic_proxy.py) | 阶段模块（可单独运行）：⑤-⑥ 属性代理、点号访问的 dict |
| [04_inspect.py](04_inspect.py) | `inspect` 模块：函数签名 / 源码 / 成员列表 / 调用栈 |
| [inspect_members.py](inspect_members.py) | 阶段模块（可单独运行）：①-② `getmembers()` / `signature()`，并提供共用示例类/函数 `Shape` / `Circle` / `greet` |
| [inspect_source.py](inspect_source.py) | 阶段模块（可单独运行）：③-④ `getsource()`、类型判断谓词 |
| [inspect_stack_docs.py](inspect_stack_docs.py) | 阶段模块（可单独运行）：⑤-⑥ 调用栈自省、自动生成帮助摘要 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
python 01_getattr_family.py     # 入口：按顺序执行 ①-⑥
python getattr_basic.py         # 阶段模块：①-③
python getattr_usage.py         # 阶段模块：④-⑥
python 02_introspection.py      # 入口：按顺序执行 ①-⑦
python introspection_objects.py # 阶段模块：①-②
python introspection_types.py   # 阶段模块：③-⑤
python introspection_callable.py # 阶段模块：⑥-⑦
python 03_magic_attrs.py        # 入口：按顺序执行 ①-⑥
python magic_getattr.py         # 阶段模块：①-②
python magic_set_delattr.py     # 阶段模块：③-④
python magic_proxy.py           # 阶段模块：⑤-⑥
python 04_inspect.py            # 入口：按顺序执行 ①-⑥
python inspect_members.py       # 阶段模块：①-②
python inspect_source.py        # 阶段模块：③-④
python inspect_stack_docs.py    # 阶段模块：⑤-⑥
```

### getattr_basic.py

- 运行命令：`python getattr_basic.py`
- 内容：演示 ① `getattr`（含 default 兜底）、② `setattr` 动态写入、③ `delattr` 动态删除
- 输出要点：`getattr(cfg, "__class__")` 打印 `<class '__main__.Config'>`（类定义在阶段模块内，代码固定 `Config.__module__ = "__main__"` 保持入口输出一致）；不存在的属性带 default 返回默认值，不带则捕获 `AttributeError`。

### getattr_usage.py

- 运行命令：`python getattr_usage.py`
- 内容：演示 ④ `hasattr` 属性检查、⑤ 命令分发器、⑥ 字典映射为属性访问（`Namespace` / `argparse.Namespace`）
- 输出要点：`commands` 中 `"fly"` 不存在时打印“未知命令，忽略”；`repr(cfg)` 打印 `Namespace({...})`；`Config` 从 `getattr_basic.py` 导入。

### introspection_objects.py

- 运行命令：`python introspection_objects.py`
- 内容：演示 ① `vars()` 实例/类属性字典、② `dir()` 可用名称列表；定义共用示例类 `Animal` / `Dog`
- 输出要点：`vars(dog)` 与 `dog.__dict__` 是同一对象；实例和函数对象 repr 含内存地址，每次运行可能不同。`Animal` / `Dog` 的 `__module__` 固定为 `__main__`，使 `type(dog)` 与 `vars(dog)` 输出与入口脚本一致。

### introspection_types.py

- 运行命令：`python introspection_types.py`
- 内容：演示 ③ `type()` 精确类型、④ `isinstance()` 类型判断、⑤ `issubclass()` 继承检查
- 输出要点：`type(dog)` 打印 `<class '__main__.Dog'>`；对比 `True` 既是 `bool` 又是 `int` 子类的差异；`isinstance` 支持类元组与 `collections.abc` 抽象基类。

### introspection_callable.py

- 运行命令：`python introspection_callable.py`
- 内容：演示 ⑥ `callable()` 判断、⑦ 运行时插件接口合规性检查
- 输出要点：类本身可调用、普通实例不可调用、实现 `__call__` 的实例可调用；合规检查打印 `✓ 合规` / `✗ 缺少方法...`。Windows 默认 GBK 控制台无法编码 `✓`/`✗`，可能抛 `UnicodeEncodeError`，可用 UTF-8 终端或 `PYTHONUTF8=1` 运行。

### magic_getattr.py

- 运行命令：`python magic_getattr.py`
- 内容：演示 ① `__getattr__` 兜底钩子、② `__getattr__` 与 `__getattribute__` 触发时机对比
- 输出要点：存在属性只经过 `__getattribute__`；不存在属性先经 `__getattribute__`，再触发 `__getattr__` 并打印找不到的信息。

### magic_set_delattr.py

- 运行命令：`python magic_set_delattr.py`
- 内容：演示 ③ `__setattr__` 拦截赋值并做类型校验、④ `__delattr__` 拦截删除并保护只读属性
- 输出要点：给 `TypedPoint.x` 赋字符串会抛 `TypeError`；删除 `Protected.id` 会抛 `AttributeError`，删除 `tag` 成功。

### magic_proxy.py

- 运行命令：`python magic_proxy.py`
- 内容：演示 ⑤ `LoggingProxy` 属性代理、⑥ `AttrDict` 点号访问的 dict
- 输出要点：读取/设置代理属性时打印 `[proxy]` 日志；`AttrDict` 的 `d.key` 与 `d["key"]` 等价，删除属性等价于删除键。

### inspect_members.py

- 运行命令：`python inspect_members.py`
- 内容：演示 ① `getmembers()` 列举成员（可按 `predicate` 过滤）、② `signature()` 参数签名与 `bind()`；定义共用示例类/函数 `Shape` / `Circle` / `greet`
- 输出要点：绑定方法 repr 含对象内存地址，每次运行可能不同；`bind("Alice", loud=True)` 加 `apply_defaults()` 后补全默认参数。经入口调用时 `Shape` / `Circle` 的 `__module__` 在 `main()` 中固定为 `__main__`，保持与入口脚本一致。

### inspect_source.py

- 运行命令：`python inspect_source.py`
- 内容：演示 ③ `getsource()` / `getsourcelines()` / `getfile()`、④ `isfunction` / `ismethod` / `isclass` 等类型判断谓词
- 输出要点：`greet` 源码来自 `inspect_members.py`；`Circle.area` 起始行号按 `inspect_members.py` 计算；经入口调用时 `getfile(Circle)` 指向入口 `04_inspect.py`，单独运行时指向 `inspect_members.py`。

### inspect_stack_docs.py

- 运行命令：`python inspect_stack_docs.py`
- 内容：演示 ⑤ `inspect.stack()` 调用栈自省、⑥ 自动生成函数帮助摘要
- 输出要点：调用栈帧显示阶段模块文件名 `inspect_stack_docs.py`、入口 `04_inspect.py` 及各自行号；自动摘要打印 `greet` 与 `Circle.__init__` 的签名、首行文档和参数列表。

## 核心概念

| 术语 | 含义 |
|------|------|
| **反射（Reflection）** | 运行时动态操作对象的属性和方法，属性名是字符串而非硬编码标识符 |
| **自省（Introspection）** | 查询对象自身的类型、属性列表、是否可调用等结构信息 |
| **`__dict__`** | 实例/类的属性字典，`vars()` 就是读它 |
| **`__getattr__`** | 属性查找失败时的兜底钩子（只在找不到时触发） |
| **`__getattribute__`** | 每次属性访问都触发（比 `__getattr__` 更底层，用错会无限递归） |

## 适用

- 根据字符串名称动态调用方法（命令分发、插件系统）
- 把字典/配置映射为对象属性访问风格
- 实现 `__getattr__` 做属性代理或懒加载
- 用 `inspect` 做调试工具、自动文档生成、框架钩子

## 不适用

- 能用普通属性访问就不要用 `getattr`——反射更慢、可读性更差
- `__getattribute__` 轻易不要重写（每次访问都触发，很容易递归崩溃）

## 核心速查

```python
# 动态读写属性
obj.name == getattr(obj, "name")
getattr(obj, "name", "默认值")   # 不存在时返回默认值而不是抛异常
setattr(obj, "name", value)
delattr(obj, "name")
hasattr(obj, "name")             # 内部调用 getattr，捕获 AttributeError

# 自省
vars(obj)                        # obj.__dict__，实例属性字典
dir(obj)                         # 所有属性名（含继承），用于探索
type(obj)                        # 精确类型
isinstance(obj, SomeClass)       # 推荐：支持继承和 Union
callable(obj)                    # 是否可以被调用

# inspect
import inspect
inspect.signature(func)          # 参数签名
inspect.getsource(func)          # 源代码字符串
inspect.getmembers(obj, inspect.ismethod)  # 所有方法
```
