# subprocess —— 启动和管理子进程

| 文件 | 内容 |
|------|------|
| [01_run.py](01_run.py) | 入口 · `subprocess.run`：基础调用 / 捕获输出 / check / cwd / env / timeout |
| [subprocess_run.py](subprocess_run.py) | 阶段模块（可单独运行）· 基础调用 / CompletedProcess / 捕获输出 / check |
| [subprocess_options.py](subprocess_options.py) | 阶段模块（可单独运行）· cwd / env / timeout |
| [02_output.py](02_output.py) | 入口 · 输出控制：PIPE / DEVNULL / 合并 stderr / 编码 / 实时流读取 |
| [subprocess_output.py](subprocess_output.py) | 阶段模块（可单独运行）· PIPE / DEVNULL / 默认输出 / stderr 三种策略 |
| [subprocess_stream.py](subprocess_stream.py) | 阶段模块（可单独运行）· encoding / errors / 实时逐行读取 |
| [03_popen.py](03_popen.py) | 入口 · `Popen`：逐行读取 / communicate / stdin 交互 / poll / wait |
| [popen_io.py](popen_io.py) | 阶段模块（可单独运行）· with 生命周期 / communicate / stdin 输入 |
| [popen_state.py](popen_state.py) | 阶段模块（可单独运行）· poll 非阻塞轮询 / wait 与死锁陷阱 |
| [04_pipe.py](04_pipe.py) | 入口 · 管道链：Python 原生替代 `cmd1 \| cmd2` / 死锁陷阱 |
| [pipe_chain.py](pipe_chain.py) | 阶段模块（可单独运行）· 两进程管道 / 三进程管道链 / communicate 安全写法 |
| [pipe_shell.py](pipe_shell.py) | 阶段模块（可单独运行）· shell=True 管道 vs Python 原生管道 |
| [05_advanced.py](05_advanced.py) | 入口 · 进阶：超时清理 / 后台进程 / shell 注入陷阱 / Windows 无窗口运行 |
| [advanced_lifecycle.py](advanced_lifecycle.py) | 阶段模块（可单独运行）· 超时清理 / 后台进程 / shell 注入陷阱 |
| [advanced_windows_async.py](advanced_windows_async.py) | 阶段模块（可单独运行）· Windows 无窗口运行 / asyncio 异步子进程 |

## 运行

标准库，无需安装，Python 3.12。在本目录执行（脚本通过 `python` 命令启动子进程，需确保 `python` 在 PATH 中）：

```bash
# 入口：按顺序运行全部 demo
python 01_run.py
python 02_output.py
python 03_popen.py
python 04_pipe.py
python 05_advanced.py

# 阶段模块：可单独运行，按学习顺序
python subprocess_run.py
python subprocess_options.py
python subprocess_output.py
python subprocess_stream.py
python popen_io.py
python popen_state.py
python pipe_chain.py
python pipe_shell.py
python advanced_lifecycle.py
python advanced_windows_async.py
```

`01_run.py` 的 ③ 会读取仓库最近 3 条 git 提交；`04_pipe.py` 当前只启用 ④ shell 管道对比，`pipe_chain.py`（①–③）需单独运行或取消入口注释。

### subprocess_run.py

运行：`python subprocess_run.py`

内容：subprocess.run ①–④ —— 基础调用、CompletedProcess 字段、capture_output + text 捕获输出、check=True 异常。

预期输出：子进程 `python --version` 版本、CompletedProcess 的 returncode / stdout / stderr / args、仓库最近 3 条 git log、`CalledProcessError: returncode: 42`。

### subprocess_options.py

运行：`python subprocess_options.py`

内容：subprocess.run ⑤–⑥ —— cwd / env 选项与 timeout 超时。

预期输出：`cwd=C:/Windows` 时子进程输出 `C:\Windows`，子进程读到 `MY_VAR: hello_sub`；等待 1 秒后打印 `超时！等了: 1 秒` 与命令列表。

### subprocess_output.py

运行：`python subprocess_output.py`

内容：输出控制 ①–② —— PIPE / DEVNULL / 默认输出目的地与 stderr 三种策略。

预期输出：不捕获时子进程输出 `我在终端`（可能因缓冲先于父进程文字出现）；PIPE 捕获 `'我在管道'`、DEVNULL 静默；stderr 分别捕获 `'out内容'` / `'err内容'`、合并为 `'err\nout'`、只取 stdout `'ok'`。

### subprocess_stream.py

运行：`python subprocess_stream.py`

内容：输出控制 ③–④ —— encoding / errors 解码控制与 Popen 实时逐行读取。

预期输出：`encoding=utf-8` 得到 `'你好，世界'`，`errors=replace` 用替换符处理坏字节；实时收到 `行 0`–`行 3`，子进程 returncode 为 0。

### popen_io.py

运行：`python popen_io.py`

内容：Popen ①–③-补 —— with 生命周期、communicate、stdin 发送数据与多行输入。

预期输出：子进程输出 `'hello from popen'` 且退出 with 后 returncode 为 0；communicate 分别拿到标准输出 / 标准错误；stdin 回复 `'你好，子进程'`；多行输入逐行打印 `→ 第一行`–`→ 第三行`。

### popen_state.py

运行：`python popen_state.py`

内容：Popen ④–⑤ —— poll 非阻塞轮询与 wait 安全用法（避免 PIPE 填满死锁）。

预期输出：轮询 0–6 后进程结束、returncode=0；无 PIPE 的 wait 返回 returncode=0。

### pipe_chain.py

运行：`python pipe_chain.py`

内容：管道链 ①–③ —— 两进程管道、三进程管道链、communicate 防死锁安全写法。

预期输出：`结果: 共 5 行`；`结果: 偶数之和: 20`；`安全管道结果: 收到 10100 字节`。

### pipe_shell.py

运行：`python pipe_shell.py`

内容：管道链 ④ —— shell=True 管道与 Python 原生 Popen 管道对比。

预期输出：`shell=True 结果: 10`、`只有最后进程的 returncode: 0`；Python 原生结果 10，且 p1 / p2 的 returncode 均为 0。

### advanced_lifecycle.py

运行：`python advanced_lifecycle.py`

内容：进阶 ①–③ —— 超时后 kill + communicate 清理、后台进程、shell 注入陷阱。

预期输出：超时清理后输出 returncode（Windows 通常 1 / Unix 为负）；后台进程打印 PID（每次变化）、父进程工作进度与最终输出；注入陷阱打印 `注入成功！`（子进程输出可能先于父进程缓冲文字）与安全 list 参数收到的原样字符串。

### advanced_windows_async.py

运行：`python advanced_windows_async.py`

内容：进阶 ④–⑤ —— Windows 无窗口运行（CREATE_NO_WINDOW）与 asyncio 异步子进程并发。

预期输出：Windows 下 `结果: 无窗口运行成功`（其他平台显示跳过）；asyncio 并发 3 个子进程依次输出 A / B / C。

## 核心概念

| 术语 | 含义 |
|------|------|
| **子进程** | 由当前 Python 进程（父进程）启动的独立操作系统进程 |
| **returncode** | 子进程退出码，0 = 成功，非 0 = 出错（Unix 约定） |
| **PIPE** | `subprocess.PIPE`，让父进程通过内存管道读写子进程的 stdin/stdout/stderr |
| **DEVNULL** | `subprocess.DEVNULL`，把输出扔进黑洞（类似重定向到 `/dev/null`） |
| **communicate()** | 一次性发完 stdin、读完 stdout/stderr，自动避免死锁，推荐优先用 |
| **shell=True** | 通过系统 shell（cmd / bash）执行命令字符串，方便但有命令注入风险 |

## 适用

- 调用系统命令（`git`、`ffmpeg`、`ping`…）并获取输出
- 启动外部程序并与其交互（发送输入、读取实时输出）
- 串联多个命令（替代 shell 管道）

## 不适用

- 只需要运行简单命令且不关心输出 → `os.system()` 够用（但不推荐）
- 需要在同一进程内并发 → `threading` / `asyncio`
- 需要跨机器执行 → `paramiko`（SSH）

## 核心速查

```python
import subprocess

# 最常用：run + 捕获输出 + 自动解码 + 出错抛异常
r = subprocess.run(["git", "log", "--oneline", "-5"],
                   capture_output=True, text=True, check=True)
print(r.stdout)          # 标准输出字符串
print(r.returncode)      # 0

# 不捕获，直接打印到终端
subprocess.run(["ls", "-l"])

# 需要实时读取输出时用 Popen
with subprocess.Popen(["ping", "127.0.0.1", "-n", "3"],
                      stdout=subprocess.PIPE, text=True) as p:
    for line in p.stdout:
        print(line, end="")
```
