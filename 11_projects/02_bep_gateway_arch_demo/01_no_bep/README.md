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

**内部结构**：

| 符号 | 作用 |
|---|---|
| `DemoServer` | 继承 `ThreadingHTTPServer`；保存 `served_count`；Windows 不开地址复用，避免两个进程静默绑定同一端口 |
| `DemoHandler` | 继承 `BaseHTTPRequestHandler`；`do_GET` / `do_POST` 按路径分发；`_send_json` 统一写 JSON；`_compute` 累加计数 |
| `main()` | 解析 `--port`，创建 `DemoServer` 并 `serve_forever()`；捕获 Ctrl+C 关闭 |

**几个容易看不懂的地方**：

- `daemon_threads = True`：每个请求由一个线程处理；设为守护线程后，主程序退出时不等待这些线程收尾。`ThreadingHTTPServer` 默认已经是 `True`，这里显式写出来方便看清。
- `allow_reuse_address = os.name != "nt"`：`os.name` 是操作系统名，Windows 为 `"nt"`、Linux/macOS 为 `"posix"`。这行在 Windows 上结果是 `False`（端口被占用时直接报错，避免两个进程静默绑定同一端口），在 Linux/macOS 上结果是 `True`（允许端口复用，Ctrl+C 后能立即重启）。
- `def log_message(self, fmt, *args): pass`：父类每处理一个请求会调用它写访问日志；`fmt` 是格式字符串（format），`*args` 是填充参数（如请求行、状态码、大小）。这里重写为 `pass` 直接吞掉日志，保持输出干净。
- `self.served_count = 0`：服务实例自己的请求计数器，启动为 0；每次 `/api/compute` 通过 `self.server.served_count += 1` 累加，`/api/status` 读它；只在内存里，重启归零。
- `# args = parser.parse_args(["--port", "8081"])`：调试预设。IDE 里取消这行注释，就会固定用 `8081` 端口、不用命令行传参；命令行运行时保持注释，使用真正的 `args = parser.parse_args()`。
- `vars(args)`：`args` 是 `argparse.Namespace` 对象（如 `Namespace(port=8081)`）；`vars(args)` 把它的属性转成字典（`{'port': 8081}`）再打印，更直观。
- `flush=True`：打印后立刻刷新输出缓冲区。服务端打印完马上进入 `serve_forever()` 阻塞，加它可保证启动日志立即出现；输出重定向到文件 / 管道时也能立刻看到。
- `sys.stdout` / `sys.stderr`：`stdout` 是标准输出（放正常结果），`stderr` 是标准错误（放错误 / 诊断），默认都显示在终端，但它们是两条独立通道（重定向时可以分开）。`for stream in (sys.stdout, sys.stderr): stream.reconfigure(encoding="utf-8", errors="replace")` 把两者编码统一成 UTF-8：Windows 下输出被重定向到文件 / 管道时默认可能是 GBK，直接打印中文会乱码或抛 `UnicodeEncodeError`。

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
| `_OPENER` | 用 `ProxyHandler({})` 绕开系统代理，避免本地请求被代理拦截 |
| `request(url, payload)` | 发 GET 或带 JSON body 的 POST，返回 `(状态码, dict)` |
| `main()` | 解析 `--port`，发 3 个请求并打印，连接失败给出启动提示 |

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
