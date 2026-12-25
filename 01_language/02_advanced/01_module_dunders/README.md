# dunder 属性 —— 双下划线特殊方法

dunder = double underscore，Python 约定的特殊名称前后各两个下划线。

| 文件 | 内容 |
|------|------|
| [01_module.py](01_module.py) | 模块级入口：`__file__` / `__name__` / `__doc__` / `__package__` / `__dict__` / `__cached__` / `__all__` / `__version__` |
| [module_identity.py](module_identity.py) | 阶段模块（可单独运行）：模块身份类 dunder ①-④ `__file__` / `__name__` / `__doc__` / `__package__` / `__spec__` |
| [module_metadata.py](module_metadata.py) | 阶段模块（可单独运行）：模块元数据类 dunder ⑤-⑧ `__dict__` / `__cached__` / `__all__` / `__version__` / `__builtins__` 等 |
| [02_class.py](02_class.py) | 类级入口：`__init__` / `__repr__` / `__eq__` / `__hash__` / `__slots__` / `__getitem__` / `__call__` / `__enter__` |
| [class_basics.py](class_basics.py) | 阶段模块（可单独运行）：① 生命周期、② 字符串表示 |
| [class_protocols.py](class_protocols.py) | 阶段模块（可单独运行）：③ 比较/哈希/真假、④ 容器模拟 |
| [class_advanced.py](class_advanced.py) | 阶段模块（可单独运行）：⑤ `__call__` / `__enter__` / `__slots__` / `__class__` |
| [03_function.py](03_function.py) | 函数级入口：`__name__` / `__qualname__` / `__defaults__` / `__annotations__` / `__code__` / `__closure__` |
| [function_basics.py](function_basics.py) | 阶段模块（可单独运行）：①-④ `__name__` / `__qualname__` / `__doc__` / `__defaults__` / `__annotations__` |
| [function_internals.py](function_internals.py) | 阶段模块（可单独运行）：⑤-⑦ `__code__` / `__closure__` / `__globals__` / `__module__` |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
python 01_module.py            # 入口：按顺序执行 ①-⑧
python module_identity.py      # 阶段模块：①-④
python module_metadata.py      # 阶段模块：⑤-⑧
python 02_class.py             # 入口：按顺序执行 ①-⑤
python class_basics.py         # 阶段模块：①-②
python class_protocols.py      # 阶段模块：③-④
python class_advanced.py       # 阶段模块：⑤
python 03_function.py          # 入口：按顺序执行 ①-⑦
python function_basics.py      # 阶段模块：①-④
python function_internals.py   # 阶段模块：⑤-⑦
```

### module_identity.py

- 运行命令：`python module_identity.py`
- 内容：演示 ①-④ 模块身份类 dunder：`__file__`、`__name__`、`__doc__`、`__package__` / `__spec__`
- 输出要点：通过 `sys.modules["__main__"]` 读取当前主脚本的属性，因此从 `01_module.py` 调用时输出与入口脚本一致；单独运行时展示本模块自身的路径与文档字符串。直接运行脚本时 `__name__` 为 `'__main__'`。

### module_metadata.py

- 运行命令：`python module_metadata.py`
- 内容：演示 ⑤-⑧ 模块元数据类 dunder：`os.__dict__`、`__cached__`、`__version__` / `__author__` / `__all__`、`__builtins__` / `__loader__` / `__annotations__`
- 输出要点：`__loader__` 打印 `SourceFileLoader` 对象，包含内存地址，每次运行地址不同；`__builtins__` 在脚本模式下是 `builtins` 模块。

### class_basics.py

- 运行命令：`python class_basics.py`
- 内容：演示 ① 生命周期（`__new__` / `__init__` / `__del__`）与 ② 字符串表示（`__repr__` / `__str__`、dataclass 自动 repr）
- 输出要点：`del obj` 立即触发 `__del__`；dataclass 的 repr 显示为 `demo02_string.<locals>.Vec(x=3, y=4)`。

### class_protocols.py

- 运行命令：`python class_protocols.py`
- 内容：演示 ③ 比较/哈希/真假（`__eq__` / `__lt__` / `__hash__` / `__bool__`）与 ④ 容器模拟（`__getitem__` / `__iter__` / `__contains__`）
- 输出要点：`hash(a)` 受 Python 哈希随机化影响，不同进程可能不同；`sorted([a, c])` 按 `__lt__` 以年龄排序。

### class_advanced.py

- 运行命令：`python class_advanced.py`
- 内容：演示 ⑤ `__call__`、`__enter__` / `__exit__`、`__slots__`、`__class__`
- 输出要点：`with Trace()` 依次打印进入和退出；`p.__class__` 固定显示 `<class '__main__.demo05_others.<locals>.Point2D'>`（类定义在阶段模块内，代码显式把 `__module__` 置为 `__main__`，保持入口输出一致）。

### function_basics.py

- 运行命令：`python function_basics.py`
- 内容：演示 ①-④ 函数基础元信息：`__name__` / `__qualname__`、`__doc__`、`__defaults__` / `__kwdefaults__`、`__annotations__`
- 输出要点：`__qualname__` 带 `demo01_name.<locals>.` 前缀；`__defaults__` 只含位置默认参数，keyword-only 默认值在 `__kwdefaults__`；`__annotations__` 是参数名到类型的字典。

### function_internals.py

- 运行命令：`python function_internals.py`
- 内容：演示 ⑤-⑦ 函数内部结构与环境：`__code__`、`__closure__`、`__globals__` / `__module__` / `__dict__`
- 输出要点：`co_filename` / `co_firstlineno` 指向定义 `calc` 的阶段模块 `function_internals.py` 及其行号；`demo_func.__module__` 固定为 `'__main__'`，保持入口脚本输出一致；`plain.__closure__` 为 `None`。

## 核心概念

### 模块级

| 属性 | 一句话 |
|------|--------|
| `__file__` | 当前文件绝对路径，配合 pathlib 定位资源 |
| `__name__` | 直接运行为 `'__main__'`，import 时为模块全限定名 |
| `__doc__` | 模块/函数/类的 docstring，`help()` 读取它 |
| `__package__` | 所属包名，顶层脚本为 `None` |
| `__all__` | 控制 `from module import *` 的导出列表 |
| `__version__` | 约定俗成的版本号，setuptools 读取 |

### 类级

| 属性 | 一句话 |
|------|--------|
| `__init__` | 初始化实例，最常用 |
| `__repr__` | 给开发者看的字符串，`eval(repr(obj))` 应能重建 |
| `__str__` | 给用户看的字符串，`print(obj)` 调用 |
| `__eq__` | `==` 运算符 |
| `__hash__` | `hash(obj)`，放到 set/dict key 的前提 |
| `__bool__` | `if obj:` 判断，优先于 `__len__` |
| `__getitem__` | `obj[i]` 取值 |
| `__call__` | 让实例像函数一样调用 |
| `__enter__` / `__exit__` | `with obj:` 上下文管理器 |

### 函数级

| 属性 | 一句话 |
|------|--------|
| `__qualname__` | 含类路径的限定名，如 `Outer.inner` |
| `__defaults__` | 位置默认参数的元组 |
| `__annotations__` | 参数和返回值的类型注解字典 |
| `__code__` | 字节码对象，含 `co_varnames` / `co_argcount` / `co_filename` |
| `__closure__` | 闭包捕获的自由变量，普通函数为 `None` |

## 核心速查

```python
# 模块
from pathlib import Path
BASE = Path(__file__).resolve().parent
if __name__ == "__main__":
    main()

# 类：让自定义类像内置类型
class Shelf:
    def __init__(self, items): self._items = items
    def __repr__(self): return f"Shelf({self._items})"
    def __len__(self): return len(self._items)
    def __getitem__(self, i): return self._items[i]
    def __contains__(self, x): return x in self._items

# 函数调试
func.__code__.co_varnames       # 参数名
func.__defaults__               # 默认值
double.__closure__[0].cell_contents  # 闭包捕获的值
```
