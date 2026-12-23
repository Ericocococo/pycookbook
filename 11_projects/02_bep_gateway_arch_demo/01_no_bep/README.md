# 01_no_bep：常规 Python 服务默认不需要 bep

> 阶段 1（L1 基线 / 由浅入深的起点）：先看清「没有 bep」的常规部署，再决定是否需要后面的注册中心、网关与控制面。第一次学从这里开始，先跑 [01_single_process.py](01_single_process.py)，再跑 [02_static_upstream.py](02_static_upstream.py)。

## 用途

这是整个学习模块最现实的起点：**普通 Python 服务（Flask / FastAPI / Tornado 都算）默认不需要 bep，多数也不需要自己在前面套一层网关。**

本目录用可运行 demo 建立"没有 bep"的基线，按顺序看清三种常规形态各自解决了什么、还缺什么：

| 形态 | 解决的问题 | 还缺什么 |
|---|---|---|
| 单进程 | 一个进程监听一个端口，客户端直连 | 并发能力有限、单点 |
| 单机多 worker | 利用多核、进程隔离、master 自动拉起崩溃 worker | 只在一台机器上 |
| 多机静态 upstream | 多机统一入口、轮询、基础故障转移与被动摘除 | 节点清单要人工维护；不懂业务状态 |

带着这个基线再去看 `02_registry/`、`03_gateway/`、`04_control_plane/`，就能分清：注册中心、网关、控制面各自补的是哪一块，而不是把一切都归因于框架。

## 内容

| 文件 | 说明 |
|---|---|
| [01_single_process.py](01_single_process.py) | 纯标准库单进程 HTTP 服务（`ThreadingHTTPServer` + `BaseHTTPRequestHandler`），路由 `/health`、`/api/status`、`/api/compute`。默认自测：启动服务线程 → 客户端直连 3 个请求（`/health`、`/api/compute`、`/api/status`）→ 打印 `served_by` / `pid` / `served_count` 与结论 → 清理；`--serve` 前台常驻（`--port` 默认 8081，`0` 由系统分配） |
| [02_static_upstream.py](02_static_upstream.py) | 3 个 `subprocess` 真进程 worker（W1/W2/W3，各自独立端口）+ 父进程内静态 upstream（轮询 + `max_fails=2` / `fail_timeout=2s` + 失败换节点重试）；杀掉 W2 演示失败重试与摘除，再起第 4 个 worker W4 但不上架，演示静态清单感知不到新节点。`finally` 里终止全部子进程；worker 子进程模式用 `--worker-port` / `--worker-name` |
| [03_multi_worker_notes.md](03_multi_worker_notes.md) | 部署速查：Flask / FastAPI / Tornado 的单机多 worker、nginx upstream、K8s Service/Ingress、与 bep 的边界。外部命令均标注"未在本机实测" |

## 运行

仅用标准库，需要 Python 3.11+；本模块在 quant311（`/d/ProgramData/anaconda3/envs/quant311/python.exe`，Python 3.11.18）环境验证通过。在任意目录都可用相对路径运行，下面以进入本目录为例；换机器时把 `PY` 换成任意 Python 3.11+ 的 `python` 即可（Git Bash 下裸 `python` 可能是 Windows Store 存根，不要直接照抄）：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"

"$PY" 01_single_process.py
"$PY" 01_single_process.py --serve
"$PY" 01_single_process.py --serve --port 9000
"$PY" 02_static_upstream.py
"$PY" 01_single_process.py --help
"$PY" 02_static_upstream.py --help
```

- `01_single_process.py`：默认自测约 0.1 秒（本机 quant311 实测 0.13 秒）；`--serve` 前台常驻，浏览器或 curl 访问 `http://127.0.0.1:8081/health`，`--port` 改端口（`0` 表示由系统分配，启动日志打印实际端口）。
- `02_static_upstream.py`：静态 upstream 演示约 6 秒（本机实测 6.4–6.5 秒；连接到已退出的 W2 的两次失败各等到 2s 转发超时），结束时自动清理全部子进程。
- 两个 demo 都绑定 `127.0.0.1` + 临时端口（`--serve` 默认 8081），请求都有超时，客户端绕开系统代理。
- 02 的子进程输出全部丢弃（`DEVNULL`），只保留父进程演示输出；无论正常结束还是异常退出都会在 `finally` 里清理。

## 演示

### 01_single_process.py：单进程直连

默认自测以端口 `0` 绑定，由系统分配空闲端口，依次发 3 个请求（`GET /health`、`POST /api/compute`、`GET /api/status`）。关键输出摘录（监听端口与 pid 每次运行不同，下文中用 `...` 代替）：

```text
服务已启动：http://127.0.0.1:...  pid=...（自测时服务与客户端在同一进程）
① GET  /health       HTTP 200 -> {'status': 'ok', 'service': 'single-process-demo', 'pid': ...}
② POST /api/compute  HTTP 200 -> served_by=single-process pid=... served_count=1
③ GET  /api/status   HTTP 200 -> served_by=single-process pid=... served_count=1
结论：单进程单实例不需要 nginx / bep / be_center；Flask 的 flask run、FastAPI 的 uvicorn app:app 都是这个形态。
已清理：服务线程已停止
```

自测时服务线程与客户端在同一个演示进程里，所以响应 `pid` 就是当前演示进程 pid；用 `--serve` 启动后再从别的进程访问，看到的才是独立服务进程的 pid。

### 02_static_upstream.py：多进程 worker + 静态 upstream

- 启动：3 个 `subprocess` 子进程 W1 / W2 / W3 各自监听一个临时端口，父进程内起一个 HTTP 服务模拟 nginx，配置写死 `UPSTREAM_NODES = (W1, W2, W3)`；父进程轮询各 worker 的 `/api/status` 等待就绪。
- ① 6 个顺序请求：严格轮询 `W1 → W2 → W3 → W1 → W2 → W3`，分布 `W1=2, W2=2, W3=2`。
- ② 预热请求 #7 落到 W1（把轮询游标推到 W2），杀掉 W2 后连发 5 个请求：客户端 5 次全部 HTTP 200；上游日志出现 `请求#8 W2 连接失败，fails=1/2` 并换 W3 重试成功，`请求#10 W2 连接失败，fails=2/2 → 摘除 2.0s` 并换 W3；第 5 个请求直接跳过处于摘除期的 W2，结果序列 `served_by=['W3', 'W1', 'W3', 'W1', 'W3']`、`W2 fails=2`。
- ③ 新起 W4 且 `/api/status` 正常，但不在静态清单里：后续 4 个请求只在 W1 / W3 之间轮询（`['W1', 'W3', 'W1', 'W3']`），直接查 W4 的 `/api/status` 得到 `served_count=0`。
- ④ 结论与清理：`upstream 已关闭；子进程 ['W1', 'W2', 'W3', 'W4'] 全部退出=True`。

关键输出摘录（端口与 pid 每次运行不同）：

```text
  worker W1: pid=...  http://127.0.0.1:...
  worker W2: pid=...  http://127.0.0.1:...
  worker W3: pid=...  http://127.0.0.1:...
静态 upstream 监听 http://127.0.0.1:...；清单写死 ['W1', 'W2', 'W3']；round-robin, max_fails=2, fail_timeout=2.0s
① 6 个顺序请求：轮询分布
  分布：W1=2, W2=2, W3=2
② 杀掉 W2 后连发 5 个请求：失败换节点重试，达 max_fails 后摘除
  预热请求#7 → W1 后终止 W2（pid=...）
[upstream] 请求#8 W2 连接失败，fails=1/2
[upstream] 请求#8 重试选中 W3 → HTTP 200
[upstream] 请求#10 W2 连接失败，fails=2/2 → 摘除 2.0s
[upstream] 请求#10 重试选中 W3 → HTTP 200
  5 个请求 served_by=['W3', 'W1', 'W3', 'W1', 'W3']；HTTP 200=5/5；W2 fails=2
③ 新起 W4 但不在静态清单：健康却接不到流量
  W4 已启动：pid=...  http://127.0.0.1:...（/api/status 正常，但清单没有 W4）
  4 个请求 served_by=['W1', 'W3', 'W1', 'W3']；直接查 W4：served_count=0
已清理：upstream 已关闭；子进程 ['W1', 'W2', 'W3', 'W4'] 全部退出=True
```

## 三种形态对照

| 维度 | 单进程 | 单机多 worker | 多机静态 upstream |
|---|---|---|---|
| 进程与端口 | 1 个进程监听 1 个端口 | 1 个 master + N 个 worker 共享 1 个监听端口 | N 台机器各跑服务；前面 1 个 nginx / 云 LB 入口<br>（本 demo 用 3 个独立子进程 + 父进程静态 upstream 模拟） |
| 入口 | 无，客户端直连 | 无；需要 TLS / 静态文件时可加 nginx | nginx upstream / 云 LB / K8s Service |
| 加节点 / 下线 | 重启进程 | 改 worker 数并重载 master | 改 upstream 清单并 reload<br>（demo 中 W4 不上架就接不到流量） |
| 健康检查 / 故障转移 | 无 | master 负责补起崩溃的 worker | `max_fails` / `fail_timeout` 被动摘除 + 失败换节点重试 |
| 典型工具 | `python app.py`<br>`flask run`<br>`uvicorn app:app` | gunicorn / uvicorn / waitress | nginx upstream / 云 LB / K8s Service |
| 需要 bep 吗 | 不需要 | 不需要 | 不需要（节点动态变化时再进入 `02_registry/`） |

单机多 worker 只在 [03_multi_worker_notes.md](03_multi_worker_notes.md) 说明，未用 demo 模拟；[02_static_upstream.py](02_static_upstream.py) 用 3 个各自独立端口的子进程 + 父进程内静态 upstream 模拟多机静态 upstream。

## 结论

- 这三个形态都**不需要 bep / be_center**；大多数 Flask / FastAPI 项目停在这里就够了。
- 单进程最简单；单机多 worker 解决进程并发与多核利用；多机静态 upstream 解决统一入口、基础负载与故障转移。
- 静态 upstream 的短板不是性能，而是**节点清单靠人工维护**：新节点不上架就一个请求都分不到，下线节点要改配置并 reload。这正是 `02_registry/` 注册中心要补的能力。
- 它也不懂**业务状态**：不知道哪台 bes 在途计算已满、不会按容量跳过忙节点、不会做重试预算。这些是 `03_gateway/` 的主角——业务感知网关需求，在真实项目里由业务代理网关（bep）实现。
- 判据不是框架：Flask、FastAPI、Tornado 在同样规模和同样语义下结论一致；多 worker 不等于网关。
- 真实 quant.core.frame 又往前走了一步：nginx 按路径转发到 Swarm 服务名（`bep:8080` 等）；节点级负载与重试在 bep，注册、健康检查摘除与控制面在 be_center。为什么它需要这层，见 `00_design/` 与后续目录。

## 对应真实项目

| 本目录 | quant.core.frame 对应 | 关系 |
|---|---|---|
| 01 的单进程服务与 `/health`、`/api/status`、`/api/compute` | `core/server/service.py` 的 `CQuantServer`、`CWebApp`、`HealthCheckHandler`、`QuoteStatusHandler` | 真实 bes 同样是"一个 Tornado 进程监听一个端口"，暴露 `/health`、`/api/status` 与 `/api/quant/backtest/*` 等业务路由；本 demo 用 `/api/compute` 模拟业务接口，只保留最小路由 |
| 02 的静态 upstream | `deploy/nginx/nginx.conf`；`deploy/nginx/dc-quant_proxy.yml`（服务 `backtest_np`，`mode: global`，发布 80 端口） | 真实 nginx 用 `resolver 127.0.0.11 valid=15s` 加 `set $upstream_bep bep:8080` 这类变量，按路径转发到 Swarm 服务名；配置里没有 `upstream {}` 块，也没有 `max_fails` / `fail_timeout` / `proxy_next_upstream` |
| 02 演示的轮询、失败重试、被动摘除 | `core/server/proxy.py` 的 `CBackendServerManager`（bep 侧用 `get_next_backtest_server` 选节点；be_center 侧用 `_health_check_servers` 主动探活摘除）、`BacktestForwardProxy`、`CBackendServer.proxy_request` | 真实项目把按节点选后端、跳过忙节点、504 换节点重试、重试预算放在 bep 里，而不是 nginx 里；所以本 demo 的静态 upstream 是"没有 bep 时的常规做法"，不是现网 nginx 的逐行复刻 |
| 02 中"W4 起来了但不在清单里" | `bin/be_proxy.py` 注册中心角色（`be_center`）；`core/server/proxy.py` 的 `_update_servers_from_config_centers` 拉取列表；bes 侧 `CServerRegistExecuter` 自注册 | 真实项目让新 bes 自动接流量，不靠改 nginx，而是 bes 启动后自注册、bep 定时拉到新列表；这就是 `02_registry/` 的内容 |

另外，真实 bes 是 Tornado 单进程 + C++ 引擎线程池（`CQuantServer`、`CBacktestExecuter`，线程数 `thread_count=0` 用满 CPU 核数），不是 gunicorn 多 worker；它在前面加 bep / be_center 是因为多节点部署与业务协调，不是因为用了 Tornado。

## 注意事项

- **标准库模拟**：01 用 `ThreadingHTTPServer` 每连接起一线程，只演示"单进程服务"，不是生产 WSGI / ASGI 服务器；`--serve` 只用于手动观察。02 用 `subprocess` 起真实 Python 进程，父进程内的 HTTP 服务模拟 nginx，真实 nginx 是独立进程或容器；02 的 worker 只暴露 `/api/status`、`/api/compute`，父进程用 `/api/status` 判断子进程就绪并读取 `served_count`。
- **外部命令未实测**：gunicorn、uvicorn、waitress、Flask、FastAPI、nginx、Kubernetes 的命令与配置见 [03_multi_worker_notes.md](03_multi_worker_notes.md)，均为通用示例；本机 quant311 没有这些 Web 框架和服务器，PATH 里也没有 nginx，Kubernetes 同样未实测。
- **端口与清理**：01 自测以端口 `0` 绑定，由系统分配空闲端口；`--serve --port` 默认 8081，`--port 0` 由系统分配并打印实际端口，端口被占用会打印错误并退出（Windows 不开启地址复用，避免两个实例静默绑定同一端口；POSIX 才开启 `SO_REUSEADDR`）。02 的 worker 端口用 `bind(("127.0.0.1", 0))` 预取，父进程 upstream 以端口 `0` 绑定；两端都关闭 Windows 地址复用。02 在 `finally` 里 `terminate()` 全部子进程（Windows 兼容，不用 `os.kill` 信号），正常与异常退出都会清理。
- **演示参数被缩短**：02 的 `max_fails=2`、`fail_timeout=2.0s`、转发超时 `2.0s` 为演示方便而设；生产 nginx 的 `fail_timeout` 默认 10s，连接/读取超时按业务配置。在本机 Windows 上，连接已退出的 W2 会一直等到 2s 转发超时才判定失败，所以两次失败共耗时约 4 秒，整个 demo 约 6 秒。
- **不是完整健康检查**：02 只演示静态 upstream 的被动摘除（失败计数）；开源 nginx 没有主动探活。真实项目里 be_center 还有心跳超时 + 主动 `GET /health`（`_health_check_servers`），`02_registry/` 会演示。
- **中文输出编码**：两个脚本在 `parse_args` 之前把 stdout / stderr 统一为 UTF-8，Windows 下重定向到文件或管道时中文不乱码（`--help` 输出同样为 UTF-8）。
- **pid 说明**：01 自测时服务线程与客户端在同一进程，响应 `pid` 是演示进程 pid；用 `--serve` 启动后从外部访问，才看到服务自身 pid。

## 相关链接

| 资源 | 内容 |
|---|---|
| [../README.md](../README.md) | 模块总览：由浅入深的学习路径、结论速览、术语表 |
| [../02_registry/README.md](../02_registry/README.md) | 下一阶段（L2 机制①）：心跳注册、拉取列表、健康检查摘除 |
| [../03_gateway/README.md](../03_gateway/README.md) | 后续阶段（L2 机制②）：按在途容量分流、故障转移、重试预算 |
| [../00_design/20261221_02_需要bep吗_决策指南.md](../00_design/20261221_02_需要bep吗_决策指南.md) | 学完后复盘：什么时候需要 / 不需要 bep |
