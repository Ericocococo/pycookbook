# 上下文管理器

`with` 语句保证资源在离开代码块时被释放——无论正常退出还是抛异常。
实现协议只需两个魔术方法；`@contextmanager` 让生成器函数直接充当上下文管理器。

| 文件 | 内容 |
|------|------|
| [01_protocol.py](01_protocol.py) | `__enter__`/`__exit__` 协议，异常参数，抑制异常 |
| [protocol_basics.py](protocol_basics.py) | 阶段模块（可单独运行）：①②`with` 等价展开、最简文件包装器 |
| [protocol_exceptions.py](protocol_exceptions.py) | 阶段模块（可单独运行）：③④`__exit__` 参数、抑制异常 |
| [protocol_patterns.py](protocol_patterns.py) | 阶段模块（可单独运行）：⑤⑥嵌套 `with`、数据库事务 |
| [02_contextmanager.py](02_contextmanager.py) | `@contextmanager`，`yield` 分界点，异常处理 |
| [contextmanager_basics.py](contextmanager_basics.py) | 阶段模块（可单独运行）：①②③最简 `@contextmanager`、执行顺序、异常处理 |
| [contextmanager_advanced.py](contextmanager_advanced.py) | 阶段模块（可单独运行）：④⑤⑥⑦类写法对比、临时目录/计时器/mock 属性 |
| [03_contextlib_tools.py](03_contextlib_tools.py) | `suppress`/`ExitStack`/`nullcontext`，`async with`/`@asynccontextmanager` |
| [contextlib_sync.py](contextlib_sync.py) | 阶段模块（可单独运行）：①②③`suppress`、`ExitStack` 动态注册与回调 |
| [contextlib_helpers.py](contextlib_helpers.py) | 阶段模块（可单独运行）：④⑤`nullcontext`、`closing` |
| [contextlib_async.py](contextlib_async.py) | 阶段模块（可单独运行）：⑥`async with` + `@asynccontextmanager` |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
# 入口：按顺序调用阶段模块
python 01_protocol.py
python 02_contextmanager.py
python 03_contextlib_tools.py

# 阶段模块：可单独运行
python protocol_basics.py
python protocol_exceptions.py
python protocol_patterns.py
python contextmanager_basics.py
python contextmanager_advanced.py
python contextlib_sync.py
python contextlib_helpers.py
python contextlib_async.py
```

### protocol_basics.py

- 命令：`python protocol_basics.py`
- 内容：上下文管理协议阶段 1（演示 ①②），`with` 等价展开与 `ManagedFile` 文件包装器。
- 输出要点：打印 `__enter__`/`__exit__` 调用顺序，以及临时文件打开、读取、关闭过程（临时文件名随机）。

### protocol_exceptions.py

- 命令：`python protocol_exceptions.py`
- 内容：上下文管理协议阶段 2（演示 ③④），`__exit__` 三个异常参数与 `SuppressErrors` 抑制异常。
- 输出要点：打印正常/异常退出时的 `exc_type` 等信息，抑制 `FileNotFoundError` 后由外部捕获 `ValueError`。

### protocol_patterns.py

- 命令：`python protocol_patterns.py`
- 内容：上下文管理协议阶段 3（演示 ⑤⑥），多变量 `with` 与 `Transaction` 事务管理器。
- 输出要点：打印两个临时文件关闭状态、事务成功 commit 与异常 rollback 流程。

### contextmanager_basics.py

- 命令：`python contextmanager_basics.py`
- 内容：`@contextmanager` 阶段 1（演示 ①②③），最简写法、嵌套执行顺序与异常处理。
- 输出要点：打印 `enter`/`exit` 顺序、内层先退出顺序，以及 `finally` 退出与 `ZeroDivisionError` 被抑制。

### contextmanager_advanced.py

- 命令：`python contextmanager_advanced.py`
- 内容：`@contextmanager` 阶段 2（演示 ④⑤⑥⑦），类写法对比、临时切换目录、可重用计时器与临时替换属性。
- 输出要点：打印两种计时耗时、切换与恢复目录、计时结果写入 dict，以及 `Config.DEBUG` 恢复；耗时数值随运行变化。

### contextlib_sync.py

- 命令：`python contextlib_sync.py`
- 内容：contextlib 工具阶段 1（演示 ①②③），`suppress`、`ExitStack` 动态注册资源与清理回调 LIFO 顺序。
- 输出要点：打印忽略异常提示、3 个临时文件读取与关闭状态、`回调B` → `回调A` 清理顺序。

### contextlib_helpers.py

- 命令：`python contextlib_helpers.py`
- 内容：contextlib 工具阶段 2（演示 ④⑤），`nullcontext` 条件性占位与 `closing` 包装 `close()` 对象。
- 输出要点：打印有锁/无锁结果、`nullcontext` 的 as 值，以及 `FakeSocket` 连接、接收、断开过程。

### contextlib_async.py

- 命令：`python contextlib_async.py`
- 内容：contextlib 工具阶段 3（演示 ⑥），`async with`、`@asynccontextmanager` 嵌套事务与失败回滚。
- 输出要点：打印异步连接建立/关闭、事务 `BEGIN`/`COMMIT`，以及异常时 `ROLLBACK` 与外部捕获。

## 核心概念

| 术语 | 含义 |
|------|------|
| **`__enter__`** | 进入 `with` 块时调用，返回值绑定到 `as` 变量 |
| **`__exit__(exc_type, exc_val, tb)`** | 离开时调用；返回 `True` 可抑制异常 |
| **`@contextmanager`** | `yield` 之前是 `__enter__`，之后是 `__exit__`；只能 `yield` 一次 |
| **`ExitStack`** | 动态注册任意数量的上下文管理器，统一在 `__exit__` 时清理 |

## 适用

- 文件、网络连接、锁、数据库事务等需要配对"打开/关闭"的资源
- 临时改变全局状态（改目录、改精度、mock）然后自动还原
- 动态数量的资源需要统一清理（用 `ExitStack`）

## 不适用

- 简单的 `try/finally` 逻辑不必封装成上下文管理器（过度抽象）

## 核心速查

```python
# 协议写法
class ManagedFile:
    def __init__(self, path): self.path = path
    def __enter__(self):
        self.f = open(self.path)
        return self.f
    def __exit__(self, exc_type, exc_val, tb):
        self.f.close()
        return False       # False = 不抑制异常

# @contextmanager 写法
from contextlib import contextmanager
@contextmanager
def managed_file(path):
    f = open(path)
    try:
        yield f            # yield 值绑定到 as 变量
    finally:
        f.close()          # 无论如何都会执行

with managed_file("data.txt") as f:
    data = f.read()

# suppress：静默指定异常
from contextlib import suppress
with suppress(FileNotFoundError):
    os.remove("tmp.txt")

# ExitStack：动态注册
from contextlib import ExitStack
with ExitStack() as stack:
    files = [stack.enter_context(open(p)) for p in paths]
```
