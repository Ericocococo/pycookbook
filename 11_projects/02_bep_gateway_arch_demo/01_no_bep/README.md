# 01_no_bep：先看只有 bes 也能跑

> 第 1 步：先看没有 bep 时最普通的部署形态。**大多数服务停在这一步，不需要 bep。**

## 学什么

先只有一个 bes（业务后端）或少量 bes，看普通部署的三种常规形态；它们都不需要 bep：

| 形态 | 常见做法 | 谁管入口 / 进程 |
|---|---|---|
| 单进程 | `flask run` / `uvicorn app:app` / `python app.py` | 进程自己监听端口 |
| 单机多 worker | `gunicorn -w 4 ...` / `uvicorn --workers 4` | gunicorn / uvicorn 进程管理器 |
| 多机静态 upstream | nginx `upstream` / 云 LB / K8s Service | 入口层或平台维护节点清单 |

**记住一句：** 节点固定、没有业务负载语义、没有跨节点协调时，不需要 bep；判据不是用了什么框架——Flask、FastAPI、Tornado 在同等规模与需求下结论相同。框架部署命令未在本机实测。

## 前置知识（通用配方里）

- 原生 `http.server` 入门：[00_stdlib_http](../../../07_backend/01_web/00_stdlib_http/README.md)
- `sys` 标准流与编码：[03_stdlib/06_sys/README.md](../../../03_stdlib/06_sys/README.md)
- `*args` / `**kwargs`：[07_star_unpack.py](../../../01_language/02_advanced/04_functions/07_star_unpack.py)
- `vars()`：[02_introspection.py](../../../01_language/02_advanced/02_reflection/02_introspection.py)
- `flush=True`：[02_print.py](../../../01_language/01_basic/02_repr/02_print.py)
- `argparse`：[03_stdlib/01_argparse/](../../../03_stdlib/01_argparse/README.md)

## 目录里的文件

| 文件 | 角色 | 作用 |
|---|---|---|
| [01_single_process.py](01_single_process.py) | **服务端** | 单进程监听一个端口，提供 `/health`、`/api/compute`、`/api/status` |
| [02_single_process_client.py](02_single_process_client.py) | **客户端** | 连上服务端，依次发 3 个请求，打印响应 |
| [03_static_upstream.py](03_static_upstream.py) | **静态 upstream 演示入口** | 启动 3 个 worker 子进程 + 父进程 upstream，演示轮询、失败摘除与新节点收不到流量 |
| [worker_service.py](worker_service.py) | **worker 子进程服务** | 被 `03_static_upstream.py` 自动启动；提供 `/api/status`、`/api/compute`，也可单独运行 |
| [upstream.py](upstream.py) | **静态 upstream 逻辑（内部模块）** | 轮询、被动摘除、失败换节点重试与转发；被 `03_static_upstream.py` 导入，不单独运行 |

## 运行

只用标准库，Python 3.11+。在仓库根目录执行（Git Bash）：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"

# 第 1 个 demo：单进程服务（终端 1 启动服务，Ctrl+C 停止）
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/01_single_process.py

# 另开终端 2：运行客户端，发 3 个请求
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/02_single_process_client.py

# 第 2 个 demo：多进程 + 静态 upstream（自动运行、自动清理）
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/03_static_upstream.py
```

也可以进入本目录后直接 `"$PY" 脚本名.py`；可独立运行的 `01`、`02`、`03`、`worker_service.py` 都支持 `--help`。

### 01_single_process.py（服务端）

**作用**：只演示服务端。一个进程监听一个端口，提供 3 个接口；没有客户端逻辑，也没有多进程、网关或注册中心。

**参数**：

| 参数 | 默认 | 作用 |
|---|---|---|
| 不传参数 | `8081` | 监听 `127.0.0.1:8081`，前台常驻，Ctrl+C 退出 |
| `--port PORT` | `8081` | 指定监听端口；`0` 表示由系统分配并打印实际地址 |
| `--help` | — | 查看帮助 |

**启动**：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/01_single_process.py
# 指定端口：
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/01_single_process.py --port 9000
```

启动日志：

```text
[参数] {'port': 8081}
[serve] 监听 http://127.0.0.1:8081  pid=42160，Ctrl+C 退出
```

**接口**：

| 方法 | 路径 | 返回 / 行为 |
|---|---|---|
| `GET` | `/health` | `{"status": "ok", "service": "single-process-demo", "pid": <pid>}` |
| `GET` | `/api/compute` | 计数 +1，返回 `served_by`、`pid`、`served_count`、`info`（`method=GET`） |
| `POST` | `/api/compute` | 读取 JSON body，计数 +1，`info` 带 `method=POST` 与 `body` |
| `GET` | `/api/status` | `{"status": 0, "data": {"served_by": ..., "pid": ..., "served_count": ...}}` |
| 其他 | 任意路径 | `404 + {"status": -1, "msg": "not found..."}` |

字段说明：

| 字段 | 含义 |
|---|---|
| `served_by` | 服务实例名，本 demo 固定为 `single-process` |
| `pid` | 当前服务进程 ID |
| `served_count` | 累计处理的 `/api/compute` 请求数 |
| `info` | 请求附加信息：`method` 与 POST 的 JSON `body` |

**请求日志**：每收到请求打印 `[请求] 方法 完整 URL`（协议 + Host + 原始路径）；POST 解析出请求体后打印 `[请求体] JSON`（中文不转义）。默认访问日志仍由 `log_message` 关闭。

```text
[请求] GET http://127.0.0.1:8081/health
[请求] POST http://127.0.0.1:8081/api/compute
[请求体] {"factor": "momentum_20d", "symbols": ["000001.SZ", "600000.SH"]}
```

**内部结构**：

| 符号 | 作用 |
|---|---|
| `DemoServer` | 继承 `ThreadingHTTPServer`；保存 `served_count`；Windows 不开地址复用，避免两个进程静默绑定同一端口 |
| `DemoHandler` | 继承 `BaseHTTPRequestHandler`；`do_GET` / `do_POST` 按路径分发；`_send_json` 统一写 JSON；`_compute` 累加计数 |
| `_log_request()` | 自定义辅助方法：打印 `[请求] 方法 完整 URL`（Host 头 + 原始路径） |
| `_log_body(body)` | 自定义辅助方法：打印 `[请求体] JSON` |
| `main()` | 解析 `--port`，创建 `DemoServer` 并 `serve_forever()`；捕获 Ctrl+C 关闭 |

**几个容易看不懂的地方**：

- `daemon_threads = True`：每个请求由一个线程处理；设为守护线程后，主程序退出时不等待这些线程收尾。`ThreadingHTTPServer` 默认已经是 `True`，这里显式写出来方便看清。
- `allow_reuse_address = os.name != "nt"`：`os.name` 是操作系统名，Windows 为 `"nt"`、Linux/macOS 为 `"posix"`。这行在 Windows 上结果是 `False`（端口被占用时直接报错，避免两个进程静默绑定同一端口），在 Linux/macOS 上结果是 `True`（允许端口复用，Ctrl+C 后能立即重启）。
- `serve_forever(poll_interval=0.2)`：`serve_forever` 来自继承链上的 `socketserver.BaseServer`（`ThreadingHTTPServer` → `ThreadingMixIn` → `HTTPServer` → `TCPServer` → `BaseServer`）。它做四件事：把监听 socket 注册到 selector → 循环等待新连接 → 有连接就调用请求处理流程 → 一直运行到 `shutdown()` 被调用或被 Ctrl+C 中断。`select` 是 I/O 多路复用等待：交给操作系统监听 socket 是否“可读 / 有新连接”，不是数据库查询；没有连接时最多阻塞 `poll_interval` 秒（默认 `0.5`），有新连接会立即返回。`poll_interval` 不是请求处理间隔，也不控制响应时间；调小只会让关闭请求被更快检查到，代价是空闲时唤醒更频繁。
- `def log_message(self, fmt, *args): pass`：这是重写父类已有方法；父类每处理一个请求会调用它写访问日志，`fmt` 是 format 的缩写，指格式字符串，`*args` 是填充参数（如请求行、状态码、大小）。这里重写为 `pass` 直接吞掉默认访问日志；请求方法和请求体改由自定义的 `_log_request()` / `_log_body()` 打印。
- `do_GET` / `do_POST` / `_send_json`：`BaseHTTPRequestHandler` 没有默认的 `do_GET` / `do_POST`；父类 `handle_one_request` 按请求方法动态查找 `do_<METHOD>`，找不到就返回 501，子类只是按约定实现。`_send_json` 是本类新增的辅助方法，父类没有。
- `self.path`：不是自己定义的属性；父类 `BaseHTTPRequestHandler.parse_request()` 解析请求行后把路径写入实例（同时写 `self.command`、`self.request_version` 等）。值可能带查询串，如 `/api/status?x=1`，所以代码用 `urllib.parse.urlsplit(self.path).path` 取纯路径。
- `self.headers`：也是父类 `parse_request()` 解析**请求头**后写入的属性，类型是 `http.client.HTTPMessage`（类似字典，键名大小写不敏感）。`self.headers.get("Content-Length")` 读取客户端声明的请求体字节数；客户端没有带这个头时返回 `None`，所以代码写 `int(self.headers.get("Content-Length") or 0)` 兜底。注意它和响应头不是一回事：响应头是 `self.send_header(...)` 写出去的。
- `self.rfile` / `self.wfile`：父类 `setup()` 把客户端 socket 连接包装成两个二进制文件对象：`self.rfile` 用 `'rb'` 模式读请求体（字节），`self.wfile` 用 `'wb'` 模式写响应体（字节）。`self.rfile.read(length)` 表示从请求流中读 `length` 个字节；TCP 是字节流、没有消息边界，请求体没有“读完”标记，所以要先用 `Content-Length` 知道读多少字节，再 `.decode("utf-8")` 还原成字符串，最后 `json.loads()` 解析成字典。
- `self.server.served_count`：`self.server` 不是 `DemoHandler` 自己定义的属性。服务器收到请求后创建 `DemoHandler(request, client_address, self)`，第三个参数就是 `DemoServer` 实例；父类 `BaseHTTPRequestHandler.__init__` 把它保存为 `self.server`。`served_count` 在 `DemoServer.__init__` 里初始化为 0，所以所有请求处理函数通过 `self.server` 读写的是同一个服务级计数器，而不是每个请求各自一份；只在内存里，重启归零。
- `json.dumps(..., ensure_ascii=False)`：`ensure_ascii` 控制非 ASCII 字符（如中文）是否转成 `\uXXXX`。默认 `True` 会把“中文”写成 `"\u4e2d\u6587"`；`False` 保留“中文”原样，再 `.encode("utf-8")` 写入响应体。是否开启不影响 `json.loads()` 解码结果，只影响传输文本的可读性和字节大小（中文 UTF-8 通常比 `\uXXXX` 更短）。性能上两者没有明显差别（本机 CPython 3.11 微基准差异在噪声内）；中文数据用 `ensure_ascii=False` 字节更少，通常也不会更慢。
- `.encode("utf-8")` / `.decode("utf-8")`：`str` 是 Unicode 文本，网络和文件读写用 `bytes`。发送前用 `.encode("utf-8")` 把字符串编码成 UTF-8 字节串；接收后用 `.decode("utf-8")` 把字节串解码回字符串，再交给 `json.loads()`。`len(raw)` 得到的是字节数，所以 `Content-Length` 是 `len(raw)` 而不是字符数。
- `# args = parser.parse_args(["--port", "8081"])`：调试预设。IDE 里取消这行注释，就会固定用 `8081` 端口、不用命令行传参；命令行运行时保持注释，使用真正的 `args = parser.parse_args()`。
- `vars(args)`：`args` 是 `argparse.Namespace` 对象（如 `Namespace(port=8081)`）；`vars(args)` 把它的属性转成字典（`{'port': 8081}`）再打印，更直观。
- `flush=True`：打印后立刻刷新输出缓冲区。服务端打印完马上进入 `serve_forever()` 阻塞，加它可保证启动日志立即出现；输出重定向到文件 / 管道时也能立刻看到。
- `sys.stdout` / `sys.stderr`：`stdout` 是标准输出（放正常结果），`stderr` 是标准错误（放错误 / 诊断），默认都显示在终端，但它们是两条独立通道（重定向时可以分开）。`for stream in (sys.stdout, sys.stderr): stream.reconfigure(encoding="utf-8", errors="replace")` 把两者编码统一成 UTF-8：Windows 下输出被重定向到文件 / 管道时默认可能是 GBK，直接打印中文会乱码或抛 `UnicodeEncodeError`。
- `server.server_address[1]`：`server_address` 是 `(host, port)` 元组，`[0]` 是监听地址、`[1]` 是实际监听端口。构造服务器时传 `--port 0` 会让系统选空闲端口，因此要用 `server.server_address[1]` 拼 URL 和打印监听地址，不能直接用 `args.port`（此时它是 0）。

`serve_forever(poll_interval)` 的行为可以记成下面四行：

| 情况 | `select(poll_interval)` 的行为 |
|---|---|
| 有新连接来了 | 立即返回，不用等 `poll_interval` |
| 一直没有新连接 | 最多阻塞 `poll_interval` 秒，超时后返回空结果 |
| 超时返回后 | 循环检查是否收到了 `shutdown()` 请求，执行 `service_actions()`，然后继续等 |
| 结束条件 | `shutdown()` 被调用，或进程被 Ctrl+C 中断 |

**注意事项**：

- 端口被占用时打印 `[错误] 端口 8081 无法监听` 并退出，换 `--port` 即可。
- `--port 0` 时看启动日志里的实际地址，客户端也要传同一个端口。
- 没有 `--serve` 参数：服务端默认就是前台常驻模式，Ctrl+C 停止。

### 02_single_process_client.py（客户端）

**作用**：只演示客户端。先连上 `01_single_process.py` 启动的服务，再依次发：

1. `GET /health`；
2. `POST /api/compute`（带 JSON body）；
3. `GET /api/status`。

**参数**：

| 参数 | 默认 | 作用 |
|---|---|---|
| 不传参数 | `8081` | 请求 `http://127.0.0.1:8081` |
| `--port PORT` | `8081` | 服务端端口，需与 `01_single_process.py --port` 一致 |
| `--help` | — | 查看帮助 |

**运行**（先保证终端 1 的服务已经启动）：

```bash
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/02_single_process_client.py
# 服务端用了 9000 端口时：
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/02_single_process_client.py --port 9000
```

输出示例：

```text
[参数] {'port': 8081}
① GET  /health       HTTP 200 -> {'status': 'ok', 'service': 'single-process-demo', 'pid': 42160}
② POST /api/compute  HTTP 200 -> served_by=single-process pid=42160 served_count=1
③ GET  /api/status   HTTP 200 -> served_by=single-process pid=42160 served_count=1
结论：单进程单实例不需要 nginx / bep / be_center；Flask 的 flask run、FastAPI 的 uvicorn app:app 都是这个形态。
```

**没启动服务端时**：客户端打印 `[错误] 请求 http://127.0.0.1:8081 失败：...` 并提示先启动 `01_single_process.py`，退出码 1。

**内部结构**：

| 符号 | 作用 |
|---|---|
| `_OPENER` | `urllib.request.build_opener(ProxyHandler({}))` 创建可复用的请求发送器；空字典 `{}` 表示不使用任何代理，禁用系统 / 环境变量代理，避免本地 `127.0.0.1` 请求被环境代理拦截 |
| `_build_request(url, payload)` | 构造 `Request`：`payload=None` 发 GET，否则转成 JSON 作为 POST 请求体 |
| `request(url, payload)` | 方式一：用 `urllib.request.urlopen(req, ...)` 发送，走默认 opener（可能使用系统代理）；这里演示**不用 `with`**，在 `finally` 中手动 `resp.close()` |
| `request_no_proxy(url, payload)` | 方式二：用自定义 `_OPENER.open(req, ...)` 发送，禁用系统 / 环境变量代理（本 demo 用这个）；这里用 **`with ... as resp`**，退出代码块自动 `close()` |
| `get_health(base)` | 发 ① `GET /health` 并打印返回结果 |
| `post_compute(base)` | 发 ② `POST /api/compute` 并打印 `served_by` / `pid` / `served_count` |
| `get_status(base)` | 发 ③ `GET /api/status` 并打印服务端状态 |
| `main()` | 解析 `--port`，按顺序调用 3 个请求函数，连接失败给出启动提示 |

每个接口对应一个请求函数，`main()` 只负责参数解析、顺序编排和统一异常处理。

`payload` 不是缩写，英文原义是“有效载荷”：在 HTTP 请求里指请求体携带的业务数据。客户端 `post_compute` 里的 `payload` 是 Python 字典，`_build_request()` 会把它转成 JSON 字符串放进 POST 请求体；服务端 `do_POST` 读取请求体后再解析回 JSON。GET 请求没有请求体，所以 `get_health` / `get_status` 不传 `payload`。

发送 `Request` 的两种方式都写成了实际函数：

- **不需要禁用代理**：`request()` 直接用 `urllib.request.urlopen(req, timeout=timeout)`，代码更短，使用默认 opener（可能读取系统 / 环境代理配置）；
- **需要禁用系统 / 环境代理**（本 demo 访问 `127.0.0.1`）：`request_no_proxy()` 先构造 `_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))`，再用 `_OPENER.open(req, timeout=timeout)` 发送。

两者都用 `_build_request()` 构造 `Request`（URL、方法、请求体），`get_health` / `post_compute` / `get_status` 调用的是 `request_no_proxy()`。

`with` 与手动关闭的区别：`urlopen()` / `_OPENER.open()` 返回的 `HTTPResponse` 支持上下文管理器，`with ... as resp` 在代码块结束时自动调用 `resp.close()`，抛异常也会关闭；不用 `with` 时则要像 `request()` 那样自己 `try/finally` 中调用 `resp.close()`，否则可能遗漏关闭连接。两种写法效果等价，推荐优先用 `with`。

### 03_static_upstream.py（多进程 + 静态 upstream）

**作用**：演示「没有 bep/注册中心，直接 nginx upstream 多台服务」的常规形态。没有 `--serve` 模式，**默认运行就是一次完整演示**（约 6 秒），自动起子进程、跑完 3 个场景、清理退出。

**参数**：

| 参数 | 默认 | 作用 |
|---|---|---|
| 不传参数 | 演示模式 | 启动 3 个 worker 子进程 + 父进程 upstream，跑完 3 个场景后清理 |
| `--help` | — | 查看帮助 |

> worker 子进程由 `worker_service.py --port ... --name ...` 启动；父进程 upstream 逻辑来自 [upstream.py](upstream.py)。

**运行**：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/03_static_upstream.py
```

**执行流程**：

1. 父进程选 3 个随机端口，启动 3 个独立 Python 子进程 W1 / W2 / W3；父进程起本地 HTTP 服务模拟 nginx upstream，静态清单写死为 `W1, W2, W3`。
2. **① 轮询分布**：6 个顺序 `GET /api/compute` 均匀落到 3 个 worker。
3. **② 杀掉 W2**：发预热请求后 `terminate()` 结束 W2；再发 5 个请求，轮到 W2 时连接失败并换节点重试，连续失败达到 `max_fails=2` 后摘除 `fail_timeout=2s`，5 个请求仍全部 200。
4. **③ 新起 W4**：启动健康的新 worker W4，但清单没改；4 个请求仍只在 W1 / W3 间分配，直接查 W4 的 `/api/status` 得到 `served_count=0`。
5. **清理**：关闭父进程 upstream，终止全部 worker 子进程。

输出示例（端口、pid 每次不同）：

```text
启动 3 个 worker 子进程 + 父进程静态 upstream（模拟 nginx upstream）
  worker W1: pid=23488  http://127.0.0.1:52654
  worker W2: pid=8360   http://127.0.0.1:52655
  worker W3: pid=21660  http://127.0.0.1:52656
静态 upstream 监听 http://127.0.0.1:52657；清单写死 ['W1', 'W2', 'W3']；round-robin, max_fails=2, fail_timeout=2.0s

① 6 个顺序请求：轮询分布
  分布：W1=2, W2=2, W3=2

② 杀掉 W2 后连发 5 个请求：失败换节点重试，达 max_fails 后摘除
[upstream] 请求#8 W2 连接失败，fails=1/2
[upstream] 请求#8 重试选中 W3 → HTTP 200
[upstream] 请求#10 W2 连接失败，fails=2/2 → 摘除 2.0s
[upstream] 请求#10 重试选中 W3 → HTTP 200
  5 个请求 served_by=['W3', 'W1', 'W3', 'W1', 'W3']；HTTP 200=5/5；W2 fails=2

③ 新起 W4 但不在静态清单：健康却接不到流量
  W4 已启动：pid=44460  http://127.0.0.1:59489（/api/status 正常，但清单没有 W4）
  4 个请求 served_by=['W1', 'W3', 'W1', 'W3']；直接查 W4：served_count=0

结论：静态 upstream 解决多机入口、轮询、被动摘除，但清单写死，W4 接不到流量；节点动态上下线需要注册中心（02_registry）。
已清理：upstream 已关闭；子进程 ['W1', 'W2', 'W3', 'W4'] 全部退出=True
```

**模拟出来的接口**：

| 角色 | 方法 / 路径 | 返回 |
|---|---|---|
| 父进程 upstream | `GET /api/compute` | 按静态清单选 worker 转发；全部失败时返回 502 + `{"msg": "all upstream nodes failed"}` |
| worker | `GET /api/status` | `{"worker": "W1", "served_count": 0}` |
| worker | `GET /api/compute` | `served_count += 1`，返回 `{"served_by": "W1", "pid": <子进程 pid>}` |

**演示参数**：

| 常量 | 本 demo | 真实 nginx 对应参数 / 说明 |
|---|---|---|
| `UPSTREAM_NODES` | `("W1", "W2", "W3")` | 静态 `upstream` 后端清单，节点变更必须改配置并 reload |
| `MAX_FAILS` | `2` | `max_fails`，失败达到该值后在 `fail_timeout` 内摘除 |
| `FAIL_TIMEOUT` | `2.0s` | `fail_timeout`，摘除持续时间；到期后重新放回轮询 |
| `FORWARD_TIMEOUT` | `2.0s` | 转发到 worker 的超时 |
| `REQUEST_TIMEOUT` | `5.0s` | 客户端请求父进程 upstream 的超时 |

> 本 demo 只演示**被动健康检查**（连接失败计数），没有主动探活；开源 nginx 本身也不带主动探活。

**内部结构**：

| 符号 | 作用 |
|---|---|
| `start_worker()` / `stop_worker()` | 用 `python worker_service.py --port ... --name ...` 启停 worker 子进程 |
| `call_compute()` | 发业务请求并取出 `served_by` |
| `run_demo()` | 编排 ① ② ③ 三个场景并在 `finally` 中清理 |

> worker 子进程服务见 [worker_service.py](worker_service.py)，upstream 轮询/摘除/重试逻辑见 [upstream.py](upstream.py)。

**常见问题**：

- 为什么没有 `--serve`？这个脚本演示「父进程 upstream + 多个 worker 子进程」的一次性对比，直接运行就是完整演示；要手动常驻体验单个服务，用 `01_single_process.py` + `02_single_process_client.py`。
- 为什么场景②约 4 秒？Windows 上转发到已退出的 W2 会等到 2s 超时才判定失败，连续两次失败触发摘除。
- 为什么 W4 正常却接不到请求？静态 upstream 只读写死的 `UPSTREAM_NODES`；这正是下一阶段 [02_registry](../02_registry/README.md) 要解决的问题。

### worker_service.py（worker 子进程服务）

**作用**：模拟一个最小的后端 worker（真实的 bes 节点）。`03_static_upstream.py` 启动时用子进程方式自动启动 3 个实例（W1 / W2 / W3），演示完再关闭；也可以手动单独启动来观察。

**参数**：

| 参数 | 默认 | 作用 |
|---|---|---|
| `--port PORT` | `9001` | 监听端口；`0` 表示由系统分配 |
| `--name NAME` | `W1` | worker 名称，会出现在 `/api/status`、`/api/compute` 的返回里 |
| `--help` | — | 查看帮助 |

**手动运行**：

```bash
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/worker_service.py --port 9001 --name W1
# 另开终端可用 curl 验证（与 01_single_process.py 不同，这里只有两个接口）：
curl http://127.0.0.1:9001/api/status
curl http://127.0.0.1:9001/api/compute
```

**接口**：

| 方法 | 路径 | 返回 |
|---|---|---|
| `GET` | `/api/status` | `{"worker": "W1", "served_count": 0}` |
| `GET` | `/api/compute` | `served_count += 1`，返回 `{"served_by": "W1", "pid": <pid>}` |
| 其他 | 任意路径 | `404 + {"status": -1, "msg": "not found: ..."}` |

**内部结构**：

| 符号 | 作用 |
|---|---|
| `WorkerServer` | 继承 `ThreadingHTTPServer`；保存 `name` 与 `served_count` |
| `WorkerHandler` | 路由 `/api/status`、`/api/compute`，统一 `_send()` 写 JSON |
| `main()` | 解析 `--port` / `--name`，监听并 `serve_forever()`，Ctrl+C 关闭 |

### upstream.py（静态 upstream 逻辑，内部模块）

**作用**：把「nginx upstream 模拟」单独抽出来，供 [03_static_upstream.py](03_static_upstream.py) 导入。**本文件没有独立入口，不单独运行**；想跑起来看效果请运行 `03_static_upstream.py`。

内容：

| 符号 / 常量 | 作用 |
|---|---|
| `StaticUpstream` | 固定节点清单 + 轮询游标 `cursor` + 失败计数 `fails` + `fail_until` 摘除期；`_pick()` 选节点，`forward()` 失败换节点重试 |
| `UpstreamHandler` | 父进程模拟 nginx，把 `/api/compute` 转发给 `StaticUpstream.forward()` |
| `LocalServer` / `JsonHandler` | `ThreadingHTTPServer` 与公共 JSON 响应基类 |
| `pick_free_port()` / `wait_ready()` / `get_json()` | 取随机端口、等待 worker 就绪、发 GET 并解析 JSON |
| `MAX_FAILS=2` / `FAIL_TIMEOUT=2.0` / `FORWARD_TIMEOUT=2.0` / `REQUEST_TIMEOUT=5.0` | 演示参数（对应 nginx `max_fails` / `fail_timeout` 等） |

## 与真实项目

- 真实 `quant.core.frame` 的 bes 是 **Tornado 单进程 + C++ 引擎线程池**；前置 bep、be_center 是因为多节点与业务协调，不是因为 Tornado 本身需要网关。
- 本目录 demo 用 `http.server`（`ThreadingHTTPServer`）只为零依赖教学，**不是生产服务器**；真实 bep 用 Tornado，自带 HTTP 服务器和异步 HTTP 客户端，详见 [00_design/](../00_design/20261221_01_架构拆解与需求映射.md)。

下一步：[02_registry →](../02_registry/README.md)
