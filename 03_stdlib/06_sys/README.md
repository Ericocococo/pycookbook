# sys —— Python 解释器接口与运行时信息

| 文件 | 内容 |
|------|------|
| `01_info.py` | 版本、平台、路径、数值限制等解释器静态信息 |
| `02_path_modules.py` | 模块搜索路径 sys.path、已加载模块缓存 sys.modules、import 机制钩子 |
| `03_io.py` | 入口 · 标准流 stdin/stdout/stderr、编码查询、输出重定向 |
| `streams_basic.py` | 阶段模块（可单独运行）· 零基础：stdout / stderr、`print(file=...)`、`write()`、`fileno()` |
| `io_streams.py` | 阶段模块（可单独运行）· 标准流属性 / 原始流引用 / 编码查询 |
| `io_output.py` | 阶段模块（可单独运行）· stdout 重定向 / write vs print / flush / stream 参数 |
| `04_argv_exit.py` | 命令行参数解析、sys.exit 与 SystemExit 捕获、解释器启动标志 |
| `05_internals.py` | 入口 · 引用计数、对象大小、递归深度、字符串驻留、异常信息 |
| `internals_memory.py` | 阶段模块（可单独运行）· 引用计数 / 对象大小 / 递归深度限制 |
| `internals_runtime.py` | 阶段模块（可单独运行）· 字符串驻留 / 解释器关闭 / 异常信息 |

## 运行

标准库，无需安装，Python 3.12。在本目录执行：

```bash
# 入口：按顺序运行全部 demo
python 01_info.py
python 02_path_modules.py
python 03_io.py
python 04_argv_exit.py
python 05_internals.py

# 阶段模块：可单独运行，按学习顺序
python streams_basic.py
python io_streams.py
python io_output.py
python internals_memory.py
python internals_runtime.py
```

`03_io.py` / `io_output.py` 会在脚本旁 `data/` 目录写入 `pprint_out.txt`（已被 `.gitignore` 忽略）。

### streams_basic.py

运行：`python streams_basic.py`

内容：标准流零基础 ①–④ —— `print()` 默认写 stdout、`file=sys.stderr` 写 stderr、`write()` 不自动换行、`fileno()` 查看文件描述符、两条通道独立重定向。

预期输出：`① stdout：这是一条正常结果`、`② stdout.write：不自动换行，需要自己写 \n`、`③` 三个流的 fileno（0 / 1 / 2）、`④ 正常结果 -> stdout`；其中 `stderr.write`、`file=sys.stderr` 和 `④ 诊断信息 -> stderr` 写在标准错误，终端默认都能看到，重定向后分别进入不同文件。

重定向练习：

```bash
python streams_basic.py > out.txt 2> err.txt
# out.txt 只包含 stdout 内容；err.txt 只包含 stderr 内容
```

### io_streams.py

运行：`python io_streams.py`

内容：标准流 ①–③ —— sys.stdin / sys.stdout / sys.stderr 属性、原始流引用、编码与 Windows 版本查询。

预期输出：stdout / stderr 的 type、fileno（1 / 2）、encoding、line_buffering、errors；`sys.__stdout__ is sys.stdout` 等均为 True；getdefaultencoding / getfilesystemencoding 为 utf-8，Windows 下输出 getwindowsversion 详情（非 Windows 显示不可用提示）。

### io_output.py

运行：`python io_output.py`

内容：标准流 ④–⑦ —— 重定向 stdout 到 StringIO、write vs print、flush、stream 参数。

预期输出：捕获 greet 的 4 行输出；write 返回字符数 18，`print(sep='|', end='!')` 输出 `A|B|C!`（stderr 另有错误提示）；flush 进度 `1.. 2.. 3.. 完成`；pprint 结果写入 `data/pprint_out.txt`。

### internals_memory.py

运行：`python internals_memory.py`

内容：解释器内部机制 ①–③ —— getrefcount 引用计数、getsizeof 各类型大小、递归深度限制。

预期输出：列表 a 的 refcount 依次为 2 / 3 / 2 / 3；17 类对象字节大小表；递归限制临时设为 60 捕获 RecursionError 后恢复 1000。

### internals_runtime.py

运行：`python internals_runtime.py`

内容：解释器内部机制 ④–⑥ —— intern 字符串驻留、is_finalizing、exc_info 异常三元组。

预期输出：intern 前后 `is` 对比与适用场景说明；`is_finalizing()` 为 False 且 ResourceWatcher 正常析构；except 块内外 exc_info 分别为异常三元组与 `(None, None, None)`，嵌套异常显示 ValueError / RuntimeError。

## 核心概念

| 名称 | 文件描述符 | 用途 | 说明 |
|---|---|---|---|
| `sys.stdin` | 0 | 标准输入 | 程序读取输入的默认来源（键盘、管道、重定向文件） |
| `sys.stdout` | 1 | 标准输出 | `print()` 默认写到这里，放正常结果 |
| `sys.stderr` | 2 | 标准错误 | 放错误、警告、诊断信息；`traceback` 也走这里 |

`stdout` 和 `stderr` 是两条独立通道，默认都显示在终端；重定向时可以分开（`> out.txt` 只重定向 stdout，`2> err.txt` 重定向 stderr，`2>&1` 合并）。零基础示例先跑 [streams_basic.py](streams_basic.py)，再跑 [io_streams.py](io_streams.py) 看属性、[io_output.py](io_output.py) 看重定向与 `flush`。`stream.reconfigure(encoding="utf-8", errors="replace")` 用于重新设置文本流的编码和错误处理策略；Windows 下输出被重定向到文件 / 管道时默认可能使用 GBK，统一改成 UTF-8 可避免中文乱码或 `UnicodeEncodeError`。

## 适用

- 在运行时检测 Python 版本、操作系统平台，做兼容性判断
- 动态操控模块搜索路径（临时添加路径而不修改环境变量）
- 重定向标准流，捕获函数内部的 print 输出（常用于测试）
- 获取命令行参数，以简单方式替代 argparse
- 调试引用计数、内存占用、递归错误等底层问题

## 不适用

- 复杂命令行解析（多子命令、类型校验、帮助文档）→ 用 argparse / click / typer
- 跨进程的标准流交互 → 用 subprocess.PIPE
- 生产级日志重定向 → 用 logging 模块（有处理器/格式器机制）
- 长期持久化的模块热重载 → 用 importlib.reload()

## 核心速查

```python
import sys

# 版本检测
sys.version_info >= (3, 10)          # 版本比较（推荐，比字符串比较可靠）
sys.platform                         # 'win32' / 'linux' / 'darwin'

# 路径操控
sys.path.insert(0, "/my/lib")        # 临时插入搜索路径（插到最前优先）

# 模块缓存
"json" in sys.modules                # 判断是否已加载
del sys.modules["json"]              # 清除缓存，下次 import 时重新加载

# 标准流重定向（捕获输出）
import io
buf = io.StringIO()
sys.stdout = buf
print("captured")
sys.stdout = sys.__stdout__          # 恢复原始流
result = buf.getvalue()              # "captured\n"

# 退出
sys.exit(0)                          # 正常退出（code=0）
sys.exit(1)                          # 异常退出（code≠0）
sys.exit("错误信息")                  # 打印到 stderr 后以 code=1 退出

# 引用计数与大小
sys.getrefcount(obj)                 # 对象引用计数（结果比实际多 1，因调用本身临时引用）
sys.getsizeof(obj)                   # 对象字节大小（浅层，不递归子对象）
```
