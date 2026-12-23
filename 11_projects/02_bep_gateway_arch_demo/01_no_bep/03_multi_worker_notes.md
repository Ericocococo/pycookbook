# 多 worker 与 nginx 部署速查（没有 bep 时怎么做）

> 配套 [README.md](README.md) 与 [02_static_upstream.py](02_static_upstream.py)：回答"不写 bep 时，常规 Python 服务到底怎么部署"。
>
> **实测声明**：本文件中的 gunicorn、uvicorn、waitress、Flask、FastAPI、nginx、Kubernetes 命令与配置均为通用示例，**未在本机实际执行**。本机 quant311 环境（Python 3.11.18）里没有 Flask、FastAPI、uvicorn、gunicorn、waitress，PATH 里也没有 nginx。本目录能实际运行验证的是 [01_single_process.py](01_single_process.py) 与 [02_static_upstream.py](02_static_upstream.py)，两者只用标准库。

## 1. 先选形态

| 形态 | 典型场景 | 谁管进程与流量 | 基本做法 |
|---|---|---|---|
| 单进程 | 本地开发、低流量内部服务、一次性工具 | 没人管，进程自己监听端口 | `python app.py`<br>`flask run`<br>`uvicorn app:app` |
| 单机多 worker | 单机多核、要并发隔离、单机生产 | gunicorn / uvicorn 的进程管理器 | `gunicorn -w 4 ...`<br>`uvicorn --workers 4` |
| 多机静态 upstream | 多台机器、统一入口 | nginx upstream / 云 LB / K8s Service | 节点清单写配置或由平台维护 |

- 单机多 worker 通常**不需要** nginx：多 worker 自己监听同一个端口，gunicorn master / uvicorn 多进程管理器负责拉起和回收子进程。
- 多机才需要入口层：由 nginx upstream、云 LB 或 K8s Service 把流量分到多台机器。
- 需要 HTTPS、静态文件、统一域名、超时/缓冲控制时，单机也可以在前面加一层 nginx。

## 2. Flask

### 2.1 开发环境

```bash
flask --app app run --debug --port 8000
python app.py
```

- 示例里的 `python` 指任意 Python 3.11+ 解释器；本机 Git Bash 下裸 `python` 可能是 Windows Store 存根。
- 按 [README.md](README.md) 先设置 `PY`，把上面的 `python app.py` 换成 `"$PY" app.py` 即可。
- 第一条是 Flask 2.2+ 推荐写法：`--app` 指定模块或 app 对象所在文件。
- 第二条对应脚本里写了 `app.run(debug=True)` 的情况。
- `flask run` 是开发服务器，单进程（可开多线程），带调试与热重载，不要用于生产。
- 这里的 `app` 是 `app.py` 文件；如果对象叫 `application`，就写 `--app app:application`。

### 2.2 生产（Linux）：gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

- `app:app` 表示 `app.py` 里名为 `app` 的 WSGI 对象；常见写法还有 `wsgi:app`。
- `-w 4` 是工作进程数。同步 worker 下，阻塞请求靠多进程扩并发，常见起点是 CPU 核数的 1～2 倍，按 IO/CPU 比例调整。
- 进程模型：一个 master 进程监听端口，fork 出 4 个 worker 共享监听套接字；worker 崩溃后 master 自动补起。
- 请求超时用 `--timeout`（默认 30s）；优雅重载 master 可用 `kill -HUP <master_pid>`，systemd 通常封装为 `systemctl reload`。
- 挂在 nginx 后面时，要处理代理头：用 `werkzeug.middleware.proxy_fix.ProxyFix` 包装 `app`，否则 `request.remote_addr` 拿到的是 nginx 的地址。

### 2.3 生产（Windows）：waitress

gunicorn 依赖 Unix 的 fork，Windows 上跑不了；Windows 生产常用 waitress：

```bash
waitress-serve --listen=0.0.0.0:8000 app:app
```

waitress 是纯 Python 的多线程 WSGI 服务器，单进程多线程，不需要 fork。

## 3. FastAPI

### 3.1 开发与生产

```bash
uvicorn app:app --reload --port 8000
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

- 第一条是开发模式：单进程 + 热重载。
- 第二条是生产模式：4 个 worker 进程。
- `--workers 4` 由 uvicorn 拉起 4 个独立进程，每个进程一个事件循环。
- 单个 worker 内部，`async def` 路由在等待 IO 时并发处理别的请求；CPU 密集或同步阻塞代码会占住事件循环，需要靠多 worker 或线程池/进程池。
- 多个 worker 之间**内存不共享**：启动时加载到进程内存里的大对象（缓存、模型、行情快照）会每个 worker 各存一份。需要"所有 worker 统一刷新内存缓存"时，必须额外做协调（共享存储 + 版本号、信号、配置中心、或专门的协调层）。

### 3.2 gunicorn 当进程管理器

```bash
gunicorn -w 4 -k uvicorn_worker.UvicornWorker app:app
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app:app
```

- 第一条是新版写法：worker 类来自单独的 `uvicorn-worker` 包（`uvicorn_worker.UvicornWorker`）。
- 第二条是经典写法：较新版本 uvicorn 已把 `uvicorn.workers` 标记为弃用，旧项目仍常见。
- 两种写法的类名以实际安装的 uvicorn 版本文档为准。
- 用 gunicorn 管进程的好处是超时、优雅重启、日志等参数统一；只用 uvicorn 自己的 `--workers` 也可以。

## 4. Tornado（quant.core.frame 用的框架）

Tornado 自带 HTTP 服务器，不需要 gunicorn / uvicorn：

```python
import tornado.ioloop
import tornado.web
from tornado.httpserver import HTTPServer


class HealthHandler(tornado.web.RequestHandler):
    def get(self):
        self.write({"status": "ok"})


app = tornado.web.Application([(r"/health", HealthHandler)])
server = HTTPServer(app)
server.listen(8000)
tornado.ioloop.IOLoop.current().start()
```

- 多进程：`server.start(num_processes=4)` 会在 Unix 上 fork 子进程（需先 `bind` 再 `start`；Tornado 6.2 起 `bind()/start()` 这一套标记弃用，更常见是外面起多个实例再用 nginx 或编排负载）。
- 本机 quant311 的 tornado 6.6.2 已确认 `HTTPServer.start` 签名带 `num_processes`，其 docstring 明确写着 `num_processes != 1` 不支持 Windows；多进程部署未在本机实测。
- quant.core.frame 的 bes 不是 gunicorn 多 worker：它是 Tornado 单进程 + C++ 引擎线程池（`quant.core.frame/core/server/service.py` 的 `CQuantServer`、`CBacktestExecuter`，线程数 `thread_count=0` 表示用满 CPU 核数）。
- 所以 bes 的并发主要靠 C++ 线程池；它在外面加 bep / be_center，不是因为 Tornado 需要，而是因为多节点部署、业务负载与控制面协调。

## 5. nginx：多机静态入口

### 5.1 upstream 配置示例

```nginx
upstream app_backend {
    server 10.0.0.11:8000 max_fails=2 fail_timeout=10s;
    server 10.0.0.12:8000 max_fails=2 fail_timeout=10s;
    server 10.0.0.13:8000 max_fails=2 fail_timeout=10s;
    keepalive 32;
}

server {
    listen 80;
    server_name api.example.com;

    location / {
        proxy_pass http://app_backend;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
        proxy_connect_timeout 3s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        proxy_next_upstream error timeout;
        proxy_next_upstream_tries 2;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

- 负载策略：不写策略就是默认轮询，另有 `weight=3` 加权、`least_conn` 最少连接、`ip_hash` 按客户端 IP 粘滞。
- 会话状态不跨机器共享（如登录 session 存本机内存）时，才考虑用 `ip_hash` 粘滞。
- 被动健康检查：`max_fails` 与 `fail_timeout` 配合——在 `fail_timeout` 窗口内失败达到 `max_fails` 次，节点被摘除 `fail_timeout`。
- nginx 开源版没有主动健康检查（定时探 `/health`）；主动探活要靠 nginx Plus、OpenResty/Lua 脚本或外部健康检查组件。
- 重试：`proxy_next_upstream error timeout` 表示连接失败或超时换下一个节点。
- 对已发出的非幂等请求（如 POST），nginx 默认不会换节点重试，除非显式加 `non_idempotent`；计算、写入类 POST 接口要评估重复执行风险（通用行为，未在本机实测）。
- 超时：`proxy_connect_timeout`、`proxy_send_timeout`、`proxy_read_timeout` 要大于后端正常耗时、小于上游调用方（浏览器、CDN、客户端）的超时，否则会出现"nginx 先断开、后端还在算"。
- 改完 upstream 清单必须校验并重载才生效；新起的节点没写进 upstream 就永远接不到流量，这正是 [02_static_upstream.py](02_static_upstream.py) 场景 ③ 演示的现象。

```bash
nginx -t          # 校验配置语法
nginx -s reload   # 平滑重载，新 worker 用新配置，旧 worker 处理完存量连接后退出
```

### 5.2 什么时候才值得加 nginx（或云 LB / API 网关）

需要下面任意一项时，加一层入口是合理的：

- HTTPS 终止、证书管理、HTTP 跳转 HTTPS。
- 静态文件、下载目录、统一域名。
- 多台机器统一入口，按域名或路径分流到不同服务。
- 大请求体、流式响应、关闭缓冲、超长超时。
- 多机之间的基础负载与故障转移。
- 限流、基础鉴权、统一访问日志。

以下这些**不是**引入自研网关的理由：

- 单进程服务、单机多 worker 服务在无任何高级需求（无动态成员、无业务语义入口治理、无协调 / 聚合）时本身不需要网关；有这些需求时按控制面 / 网关评估。
- "压力大"先看多 worker、缓存、数据库、异步化，不是先上自研代理。
- 需要 HTTPS、登录鉴权、普通限流，用现成 nginx / API 网关 / 框架中间件即可。

## 6. Kubernetes：平台已管服务发现与入口

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: my-api
  template:
    metadata:
      labels:
        app: my-api
    spec:
      containers:
        - name: api
          image: example/my-api:1.0
          ports:
            - containerPort: 8000
          readinessProbe:
            httpGet:
              path: /ready
              port: 8000
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
```

- Deployment 管副本数；`readinessProbe` 决定 Pod 是否接流量（示例指向 `/ready`，检查依赖与预热），失败则 Pod 不进 Endpoints / EndpointSlice，Service 只把流量转给就绪 Pod；`livenessProbe` 决定是否重启（示例指向 `/health`，只检查进程存活）。`/health` 只代表进程活着，不能当作就绪判定。
- Service 提供稳定虚拟 IP 或云 LB，自动跟踪就绪 Pod，扩缩容、Pod 重建换 IP 都由平台维护——节点清单不再写死在配置里。
- Ingress 负责七层路由（域名 / 路径 / TLS），需要安装并配置 Ingress Controller（如 ingress-nginx）才生效；只建 Service 不装 controller 不等于有七层网关。
- 监控由 Prometheus 抓取各 Pod/Service 的 `/metrics`，Grafana 展示；不需要在业务入口里自己聚合同类指标。

## 7. 与 bep 的边界：多 worker ≠ 网关

| 要解决的问题 | gunicorn / uvicorn 多 worker | nginx upstream / 云 LB | bep / be_center（quant.core.frame） |
|---|---|---|---|
| 单机利用多核、进程隔离 | 主责 | 不解决 | 不解决 |
| 多机入口、基础轮询负载 | 不解决 | 主责 | 能做，但通常不靠它替代 nginx |
| 按业务在途负载 / 容量选节点、全忙返回 503 | 不解决 | 不知道业务状态 | `calc_req_count` / `request_load_capacity` |
| 连接失败 / 超时换节点 + 重试预算 | 不解决 | 有基础重试，预算与业务语义需定制 | 504 重试 + 令牌桶预算 |
| 节点动态上下线、心跳与健康检查 | 不解决 | 静态改配置或依赖平台服务发现 | 注册中心 + 心跳 + 健康检查 |
| 等全部 cms 完成后统一刷新、向所有 bes 扇出 | 不解决 | 不解决 | reload 栅栏 + 04:00 兜底全量 reload |
| 跨节点状态 / metrics / 日志聚合 | 不解决 | 需另搭监控栈 | `/api/status`、`/api/logs`（bep）与 `/metrics`（be_center） |
| 容器重建换 IP 后监控 series 不断裂 | 不解决 | 平台各有做法 | 稳定 `node_id` |

- 判据不是框架：Flask、FastAPI、Tornado 在同样规模和同样业务语义下，需要或不需要网关/控制面的结论一样。
- 多 worker 解决的是进程并发；bep 解决的是多节点业务治理。两者不在同一层，不能互相替代。
- quant.core.frame 的真实 nginx（`deploy/nginx/nginx.conf`）里没有 `upstream {}` 块，也没有 `max_fails`、`fail_timeout`、`proxy_next_upstream`：它用 `resolver 127.0.0.11 valid=15s` 配合 `set $upstream_bep bep:8080` 这类变量，按路径转发到 Swarm 服务名（服务 VIP）。
- 在真实项目里，按节点选后端、跳过忙节点、504 换节点重试发生在 bep（`core/server/proxy.py` 的 `BacktestForwardProxy`、`CBackendServer.proxy_request`）；注册表维护与主动 `GET /health` 摘除发生在 be_center（同一文件的 `CBackendServerManager.register_server`、`_health_check_servers`）。两者同源（同一份 `bin/be_proxy.py`），但部署为独立服务 / 进程 / 端口（bep 8080 带 `-c`，be_center 8060 不带 `-c`）。
- nginx 只负责按路径分流、超时/缓冲/静态下载、拦截外部注册请求。

## 8. 速查表

| 操作 | 命令 / 配置 | 说明 |
|---|---|---|
| Flask 开发运行 | `flask --app app run --debug` | 开发服务器，不能上生产 |
| Flask 生产（Linux） | `gunicorn -w 4 -b 0.0.0.0:8000 app:app` | 1 个 master + 4 个 worker 进程 |
| Flask 生产（Windows） | `waitress-serve --listen=0.0.0.0:8000 app:app` | gunicorn 不支持 Windows |
| FastAPI 开发运行 | `uvicorn app:app --reload` | 热重载，单进程 |
| FastAPI 生产运行 | `uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4` | 4 个 worker 进程，内存不共享 |
| gunicorn + uvicorn worker | `gunicorn -w 4 -k uvicorn_worker.UvicornWorker app:app` | 新版 worker 类来自 uvicorn-worker 包 |
| Tornado 单进程 | `HTTPServer(app).listen(8000)` + `IOLoop.current().start()` | 真实 bes 的形态 |
| nginx 校验配置 | `nginx -t` | 改 upstream 后先校验 |
| nginx 平滑重载 | `nginx -s reload` | 节点上架 / 下架后生效 |
| K8s 就绪探针 | `readinessProbe.httpGet.path: /ready` | 检查依赖与预热；未就绪的 Pod 不进 Service |
| K8s 存活探针 | `livenessProbe.httpGet.path: /health` | 只判断进程存活，失败由 K8s 重启容器 |
| 健康检查 | `curl -fsS http://127.0.0.1:8000/health` | 返回 200 表示进程存活；就绪检查用 `/ready` |

> 表中外部命令与配置均未在本机实测（quant311 内无这些工具），实际参数以所在环境版本为准；本目录可运行的是 [01_single_process.py](01_single_process.py) 与 [02_static_upstream.py](02_static_upstream.py)。
