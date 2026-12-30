# 原生 http.server —— 不装框架，先看懂后端 HTTP

> 学习顺序建议：先学本目录的标准库写法，再看 `01_flask/`、`02_fastapi/`、`03_tornado/`、`04_sanic/`。

`http.server` 是 Python 标准库自带的 HTTP 服务端模块（属于后端内容）。它比 socket 高一层，帮你解析 HTTP 请求；比 Flask / FastAPI / Tornado 低一层，没有路由框架、数据校验、模板和生态。官方文档定位为教学 / 调试 / 基础用途，**不直接用于生产**。

## 文件

| 文件 | 内容 |
|---|---|
| [01_hello.py](01_hello.py) | 最小可运行示例：`ThreadingHTTPServer` + `BaseHTTPRequestHandler`，GET `/health` 返回 JSON |

## 运行

只用标准库，Python 3.11+（Git Bash）：

```bash
# 终端 1：启动服务（Ctrl+C 停止）
python 01_hello.py --serve
# 或指定端口
python 01_hello.py --serve --port 9000

# 终端 2：用 curl 请求
curl http://127.0.0.1:8000/health
```

也可以直接运行自测（自动起服务 → 请求 → 清理退出）：

```bash
python 01_hello.py
```

## 01_hello.py

### 作用

演示两个标准库类的配合：

- `ThreadingHTTPServer`：监听地址端口、接收连接、每个请求开一个线程；
- `BaseHTTPRequestHandler`：解析 HTTP 请求方法/路径/请求头，按请求方法名调用子类实现的 `do_GET()` / `do_POST()` 等（父类没有默认实现，找不到时返回 501）。

### 参数

| 参数 | 默认 | 作用 |
|---|---|---|
| 不传参数 | 自测模式 | 起本地服务 → `GET /health` → 打印 → 自动关闭 |
| `--serve` | 关闭 | 前台常驻运行，Ctrl+C 停止 |
| `--port PORT` | `8000` | `--serve` 监听端口；`0` 表示由系统分配 |
| `--help` | — | 查看帮助 |

### 输出示例

自测模式：

```text
[参数] {'serve': False, 'port': 8000}
GET http://127.0.0.1:47231/health -> HTTP 200 {"status": "ok"}
结论：BaseHTTPRequestHandler 解析请求，ThreadingHTTPServer 负责监听和开线程。
已清理：服务已关闭
```

`--serve` 模式：

```text
[参数] {'serve': True, 'port': 8000}
[serve] 监听 http://127.0.0.1:8000  Ctrl+C 退出
```

### 核心代码对照

| 代码 | 含义 |
|---|---|
| `class Server(ThreadingHTTPServer)` | 继承标准库服务器：自动绑定端口、`accept` 连接、每请求开线程 |
| `class Handler(BaseHTTPRequestHandler)` | 继承请求处理器：复用 HTTP 解析与连接处理；父类按请求方法名调用 `do_GET` / `do_POST` |
| `def do_GET(self)` | 按父类约定实现的方法（不是重写）：收到 GET 请求时被父类调用；`self.path` 是父类解析请求行后写入的请求路径 |
| `self.send_response(200)` | 写 HTTP 状态码 |
| `self.send_header(...)` / `self.end_headers()` | 写响应头，最后空行结束头 |
| `self.wfile.write(body)` | 写响应体（需和 `Content-Length` 长度一致） |
| `server.serve_forever(poll_interval=0.2)` | 启动服务循环（继承自 `socketserver.BaseServer`）；`poll_interval` 是 `select` 等待新连接的最长秒数（默认 `0.5`） |
| `self.send_error(404, "Not Found")` | 返回 404 错误响应 |
| `log_message(self, fmt, *args)` | 重写父类方法：父类默认访问日志；重写为 `pass` 即关闭日志 |
| `vars(args)` | `argparse.Namespace` 转字典，方便打印参数 |
| `flush=True` | 立即刷新输出缓冲区，不等程序结束 |

### 容易看不懂的地方

- `daemon_threads = True`：每个请求的线程是守护线程，主程序退出时不等待它们收尾（`ThreadingHTTPServer` 默认已是 True）。
- `allow_reuse_address = os.name != "nt"`：`os.name` 在 Windows 上是 `"nt"`，Linux / macOS 上是 `"posix"`；Windows 关闭地址复用，避免两个进程静默绑定同一端口；其他系统开启，Ctrl+C 后可立即重启。
- `log_message(self, fmt, *args)`：这是重写父类已有方法；父类每处理一个请求会调用它写日志，`fmt` 是 format 的缩写，指格式字符串，`*args` 是填充参数。重写为 `pass` 关闭访问日志。
- `do_GET` / `do_POST` / `_send_json` 的区别：`BaseHTTPRequestHandler` 并没有默认的 `do_GET` / `do_POST`，它由 `handle_one_request` 按请求方法动态查找 `do_<METHOD>`，找不到就返回 501；子类只是按这个约定实现方法。`_send_json` 则是子类自己新增的辅助方法，父类没有。
- `self.path`：不是自己定义的属性，父类 `parse_request()` 解析请求行后写入实例（同时还会写 `self.command`、`self.request_version` 等）；值可能带查询串，如 `/health?x=1`。示例里直接判断 `self.path != "/health"`，所以带查询串会返回 404；需要忽略查询串时用 `urllib.parse.urlsplit(self.path).path`。
- `sys.stdout` / `sys.stderr`：标准输出 / 标准错误，默认都显示在终端，但属于两条独立通道；这里把两者一起 `reconfigure(encoding="utf-8", errors="replace")`，避免 Windows 重定向到文件或管道时按 GBK 编码导致中文乱码 / 报错。
- `_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))`：`build_opener()` 创建可复用的请求发送器；`ProxyHandler({})` 传入空代理映射，表示禁用系统 / 环境变量代理，避免访问 `127.0.0.1` 时被环境里的 HTTP 代理拦截。
- `server.server_address[1]`：`server_address` 是 `(host, port)` 元组，`[0]` 是监听地址、`[1]` 是实际监听端口。构造服务器时传 `port=0` 会让系统选一个空闲端口，所以要把 `args.port` 换成 `server.server_address[1]` 才能拼出真实 URL。
- `Content-Length` 必须等于响应体字节数；设置 `Content-Length` 后再 `wfile.write(body)`，客户端才知道响应什么时候结束。
- HTTP 响应结构是固定的四段：状态行（`send_response` 写入，同时带默认 `Server`/`Date` 头）→ 响应头（每个 `send_header` 写一行）→ 空行（`end_headers` 写入）→ 响应体（`wfile.write` 写入）。必须先 `end_headers()` 再写 body；`send_header` 必须在 `send_response` 之后、`end_headers` 之前调用。
- `server.serve_forever(poll_interval=0.2)`：`serve_forever` 继承自 `socketserver.BaseServer`，负责注册监听 socket → 循环等待新连接 → 有连接就处理 → 直到 `shutdown()` 或 Ctrl+C；`select` 是 I/O 多路复用等待新连接（不是数据库查询），`poll_interval` 是等待的最长秒数（默认 `0.5`），不是请求处理间隔。
- `http.server` 只适合教学和轻量工具，生产后端请用 Flask / FastAPI / Tornado / Sanic 等框架，并配 gunicorn / uvicorn / nginx。

## 前置知识与下一步

- `sys` 标准流与编码：[03_stdlib/06_sys/README.md](../../../03_stdlib/06_sys/README.md)
- `*args`：[07_star_unpack.py](../../../01_language/02_advanced/04_functions/07_star_unpack.py)
- `vars()`：[02_introspection.py](../../../01_language/02_advanced/02_reflection/02_introspection.py)
- `flush=True`：[02_print.py](../../../01_language/01_basic/02_repr/02_print.py)
- `argparse`：[03_stdlib/01_argparse/](../../../03_stdlib/01_argparse/README.md)
- 更完整的单进程服务 + 客户端 + 多进程静态 upstream 示例：[01_no_bep/README.md](../../../11_projects/02_bep_gateway_arch_demo/01_no_bep/README.md)
- 下一步：看框架如何简化这些代码 → [01_flask/README.md](../01_flask/README.md)
