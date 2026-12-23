# 03 网关：负载均衡、故障转移与重试预算

> 阶段 3（L2 机制②）：[02_registry/](../02_registry/README.md) 解决“节点在哪、谁在线”；本阶段假设网关本地已经有一份节点列表，讲 bep 在每个请求上的决策：**选谁**（按业务在途容量，而不是单纯轮询 / 连接数）、**失败怎么退**（504 换节点重试）、**怎么不放大故障**（令牌桶预算）。对应真实项目的 `BacktestForwardProxy._do_forward` 与 `CBackendServerManager`（`core/server/proxy.py`）。

## 用途

- 承接 [02_registry/](../02_registry/README.md)：注册中心只解决“知道谁在”；网关还要回答“怎么选、怎么退、怎么不放大故障”。这两组机制都在真实 `bep` 的请求处理路径上。`bep` 与 `be_center` 同源（同一份 `bin/be_proxy.py`），但部署为独立服务 / 进程 / 端口：`bep` 8080 带 `-c`（gateway mode，拉列表、转发），`be_center` 8060 不带 `-c`（config_center mode，注册表与控制面）。
- 用两个纯标准库 demo 分别拆开：
  - 负载均衡：轮询只是起点；每个后端有在途容量 `request_load_capacity`，达到容量的节点视为 busy 并跳过，全部 busy 时立即 503 限流；按路径区分角色池与是否占负载。
  - 故障转移与重试预算：只对 504 换节点重试，排除已试节点，总尝试数受 `max_retries` 与注册节点数约束；令牌桶在故障期间压住重试放大，恢复后逐次回补。
- 学完应能回答：
  - `calc_req_count` / `request_load_capacity` 在算什么，为什么它和 `least_conn` 不是一回事。
  - 哪些路由占负载、哪些不占；为什么容量打满时轻量查询也可能 503。
  - 504 / 502 / 503 / 业务错误（HTTP 200 + `status:-1`）分别怎么产生、是否重试。
  - `max_retries=3` 到底是几次；为什么重试预算能压住重试风暴，代价是什么。
  - `nginx → bep → bes` 的超时链精确口径，以及 nginx 能替代到哪一步、不能替代什么。

## 内容

| 文件 | 演示什么 | 对应真实代码（`quant.core.frame/core/server/proxy.py`） |
|---|---|---|
| [01_load_balance_busy_skip.py](01_load_balance_busy_skip.py) | ① 轮询负载均衡<br>② capacity=1 并发全忙 503<br>③ 角色路由<br>④ 计数路由 vs 不计数路由 | `CBackendServer.check_server_is_busy`<br>`CBackendServer.forward`<br>`CBackendServerManager.get_next_backtest_server`<br>`CWebProxyApp.create_app` 路由表 |
| [02_failover_retry_budget.py](02_failover_retry_budget.py) | ① 慢节点 / 断连 504 换节点重试<br>② 业务错误与 HTTP 500 不重试<br>③ 40 个请求的重试风暴与预算耗尽<br>④ 恢复回补 | `BacktestForwardProxy._do_forward`<br>`CBackendServer.proxy_request`<br>`CBackendServerManager.try_consume_retry_budget` / `refill_retry_budget`<br>`CWebProxyApp.max_retries` |

### 01：按在途容量选节点

**机制**（对应 `CBackendServer.check_server_is_busy`、`get_next_backtest_server`、`CWebProxyApp.create_app`）：

- 网关为每个后端维护 `calc_req_count`（在途业务请求数）与 `request_load_capacity`（容量）；`calc_req_count >= request_load_capacity` 即 busy。真实容量由节点注册时上报（`CServerRegistExecuter` 当前写死 `request_load_capacity: 100`）；demo 简化为网关统一的 `capacity` 属性（默认 2，按场景调整）。
- 真实 `get_next_backtest_server` 按 `curr_ser_offset` 轮询，跳过 `exclude` 与 busy 节点；全部 busy 时返回 503（真实代码有节点时 `msg="backend server busy"`，无节点时 `msg="No available backend servers"`；本 demo 的 01 只演示跳过 busy，`exclude` 在 02 演示）。
- 选节点与 `calc_req_count += 1` 必须原子：真实代码在 Tornado 单线程事件循环里，`get_next_backtest_server` 返回后到 `forward` 内 `+1` 之间没有 `await`；demo 用同一把锁复现，否则并发下会超发。
- 路由表按“命中哪个 handler”决定是否计数（真实路由表顺序敏感；demo 只实现下列三个前缀）：
  - 计数 + 占负载：`/api/quant/backtest/.*`、`/api/backtest/condition_choose_stock`、`/api/backtest/condition_choose_stock_simple` → `BacktestForwardProxy`。
  - 不计数、不占负载（仍跳过 busy 节点）：`/api/quant/backtest_param/.*`、`/api/quant/backtest/etf_allocation_weight`、`/api/quant/backtest/change_log`、`/api/quant/.*`、`/api/backtest/.*`、`/api/quote/reload_quant_data`、`/api/condition/category_list`、`/api/condition/factor` → `BacktestForwardProxyNoMetrics`。
  - 角色路由：`/api/cache/<sub>`（`CacheForward`，广播全部 `cache_update`）、`/api/read_from_cache/<sub>`（`CacheForwardDirect`，单节点）、`/api/cache/raw/(.*)`（`CacheRawForward`，单节点原样透传）→ 只到 `cache_update` 节点。

**四个场景与关键输出**：

| 场景 | 设置 | 关键输出（实测） | 说明 |
|---|---|---|---|
| ① 轮询负载均衡 | 3 个 backtest 节点，capacity=5，delay=0.02s，6 个顺序请求 | `served_by 序列：['B1', 'B2', 'B3', 'B1', 'B2', 'B3']`<br>`分布：{'B1': 2, 'B2': 2, 'B3': 2}` | 节点都空闲时，`curr_ser_offset` 顺序轮询 |
| ② busy 跳过 + 全忙 503 | capacity=1，B1 delay=0.8s，B2/B3 delay=0.5s；`threading.Barrier(4)` 同时发 4 个并发请求 | `HTTP 200 × 3 落到 ['B1', 'B2', 'B3']`<br>`非 200=[(503, 'backend server busy')]`<br>`耗时约 0.8s（本次 0.81s）；网关在途峰值=3`<br>`节点在途峰值={'B1': 1, 'B2': 1, 'B3': 1}` | “选节点 + 占名额”原子，未超发；哪个线程拿到 503 取决于抢锁顺序；全忙不排队，立即 503 |
| ③ 角色路由 | 1 个 `cache_update` 节点 CM1；`GET /api/cache/read_from_cache` | `请求: HTTP 200 served_by=CM1 role=cache_update`<br>`backtest 节点处理数：{'B1': 3, 'B2': 3, 'B3': 3} → {'B1': 3, 'B2': 3, 'B3': 3}（未变化）` | 按路径先分角色池，再在池内选节点 |
| ④ 计数 vs 不计数 | capacity=10，delay=0.3s；分别并发 5 个 param 请求与 5 个核心回测请求 | param：`HTTP 200 × 5`，`served_by={'B2': 2, 'B1': 2, 'B3': 1}`，`网关 calc_req_count 峰值=0`，`节点在途峰值={'B1': 2, 'B2': 2, 'B3': 1}`<br>核心回测：`HTTP 200 × 5`，`served_by={'B3': 2, 'B2': 1, 'B1': 2}`，`网关 calc_req_count 峰值=5`，`节点在途峰值={'B1': 2, 'B2': 1, 'B3': 2}` | param 请求确实在节点并发处理，但网关不占负载（峰值 0）；核心回测逐个占负载，本次 5 并发网关峰值=5；节点峰值分布随线程调度变化 |

### 02：只对 504 重试，并用令牌桶压制放大

**机制**（对应 `BacktestForwardProxy._do_forward`、`CBackendServer.proxy_request`、`CBackendServerManager`）：

- 节点模式（均为线程内 HTTP 服务；恢复只是把 mode 切回 `ok`，不重启端口）：
  - `ok`：HTTP 200 + `served_by`。
  - `slow`：处理 1.0s > `request_timeout` 0.3s → 网关侧超时 → 504。
  - `dead`：收到请求直接断开连接、不返回 HTTP 响应 → 连接失败 → 504 且 `need_health_check=True`。
  - `biz_error`：HTTP 200 + `{"status": -1, "msg": "业务错误"}`。
  - `http_500`：后端 HTTP 500。
- 转发主循环严格对齐真实代码：`max_attempts = max(1, min(max_retries, 注册节点数))`；轮询 + `exclude` 已试节点；只有 `status_code == 504` 且还有尝试次数且预算 ≥ 1.0（对应 `try_consume_retry_budget()`）才 `continue`；否则回填 0.1（对应 `refill_retry_budget()`）并返回响应。
- `alive_count` 是**注册表里的节点数**（真实 `sm.backtest_server_count`），不是真实存活数：dead 节点未摘除前仍计入；本 demo 固定 3 个节点、不自动摘除 dead，因此注册数始终为 3；`tried` 只防止同一请求重复尝试同一节点。
- 错误映射对齐 `proxy_request` 的 504 分支：后端有 HTTP 响应（含 4xx/5xx）原样透传；连接失败 / 请求超时（Tornado `HTTPError` 599）→ 504 且 `need_health_check=True`。真实代码其他异常 → 502，本 demo 未包含该分支。
- 演示参数与真实值对照：

| 参数 | 真实项目 | 本 demo | 依据 / 说明 |
|---|---|---|---|
| `max_retries` | 3 | 3 | `CWebProxyApp.max_retries`；**含首次的总尝试上限**，即最多重试 2 次 |
| 单次请求超时 | 30s（connect 3s，外层 `wait_for` 33s） | 0.3s | `CBackendServer.forward` 默认 `request_timeout=30`；`proxy_request` 的 `connect_timeout=3`、`request_timeout+3.0` |
| 令牌桶上限 | 100.0 | 20.0 | `CBackendServerManager.retry_budget_max`；演示缩小以便 40 个请求内看到耗尽 |
| 每次响应回填 | 0.1 | 0.1 | `retry_budget_token_ratio`；`refill_retry_budget` |
| 每次重试消耗 | 1.0 | 1.0 | `try_consume_retry_budget`；预算 < 1.0 拒绝重试 |

**场景与关键输出**（① 含 A / B / C 三个子场景，另有 ② ③ ④）：

| 场景 | 设置 | 关键输出（实测） | 说明 |
|---|---|---|---|
| ①-A 慢节点超时 | B2=`slow`（处理 1.0s），`request_timeout=0.3s`；轮询指针指向 B2 发 1 个请求 | `A. slow 1.0s>0.3s: B2:504 → B3:200；HTTP 200 status=0 served_by=B3`<br>`attempts=2 retries=1 tried=['B2', 'B3'] need_health_check=True budget=19.10` | 慢到超过 `request_timeout` 也是 504，因此触发换节点重试；预算 20.00 → 19.10 |
| ①-B 节点断连 | B2=`dead`（收到请求直接断连）；轮询指针指向 B2 发 1 个请求 | `B. dead 直接断连: B2:504 → B3:200；HTTP 200 status=0 served_by=B3`<br>`attempts=2 retries=1 tried=['B2', 'B3'] need_health_check=True budget=18.20` | 连接失败映射 504；dead 节点仍在注册列表里；`tried` 排除已试节点；摘除由健康检查负责；预算 19.10 → 18.20 |
| ①-C exclude 检查 | 指针指向 B2（`offset=1`）后排除 B2 再 `pick` | `C. exclude 生效：指针指向 B2 时排除 B2 → pick=B3` | 直观验证 `get_next_backtest_server(exclude=tried)` 的跳过逻辑；3 节点 + 3 次尝试的常规重试里轮询本身通常就不会重复，`exclude` 是 busy 跳过或回绕时的兜底保证 |
| ② 业务错误 / 500 | B1=`biz_error` 指针指向 B1 发 1 个请求；再切 B1=`http_500` 指针指向 B1 发 1 个请求 | biz_error：`HTTP 200 status=-1 msg=业务错误 served_by=B1`，`attempts=1 retries=0 tried=['B1']`，预算 18.30<br>http_500：`HTTP 500 status=-1 msg=模拟后端内部错误 served_by=B1`，`attempts=1 retries=0 tried=['B1']`，预算 18.40 | 重试只看 `status_code == 504`；业务错误与 500 都原样透传、不重试 |
| ③ 重试风暴 | B2、B3=`dead`，B1=`ok`；轮询指针归零、预算重置为 20.0；连续 40 个请求 | `200 × 21，504 × 19，总重试=23，预算 20.00 → 0.90`<br>无预算对照（同轮询推演）：`总重试=78，40 个 200`<br>示例 #01：`B1:200；attempts=1 retries=0 tried=['B1']；budget=20.00`<br>示例 #02：`B2:504 → B3:504 → B1:200；attempts=3 retries=2 tried=['B2', 'B3', 'B1']；budget=18.10`<br>示例 #12：`B2:504 → B3:504 → 预算不足(0.00)；attempts=2 retries=1 tried=['B2', 'B3']；budget=0.10`<br>示例 #40：`B3:504 → 预算不足(0.80)；attempts=1 retries=0 tried=['B3']；budget=0.90` | 前 11 个请求累计消耗 20 个令牌（期间回填 1.0，余 1.0）；#12 用掉最后 1 个令牌（B2→B3 重试一次）后预算不足，多数命中失效节点的请求 `attempts=1` 快速 504；每次响应仍回填 0.1，预算回升到 1 时偶尔放行一次重试（如 #32） |
| ④ 恢复回补 | B2、B3 模式切回 `ok`，三节点均为 `ok`；发 20 个成功请求 | `20 个请求：HTTP 200 × 20；预算 0.90 → 2.90（+2.00，每次响应 +0.1）` | 每次响应 +0.1，约 10 次成功才补回 1 个可重试令牌，避免抖动期立刻回到风暴 |

- ③ 的 200 × 21 不代表“故障没影响”：其中 10 个是直接轮询到 B1 的一次成功（#01、#13、#16、#19、#22、#24、#27、#30、#35、#38），1 个是预算回升后重试一次成功（#32），10 个是故障初期（#02~#11）各消耗 2 个令牌换来的成功；19 个 504 则是预算耗尽后“连 B1 都没轮到试”的快速失败。这是令牌桶的取舍：**宁可部分请求快速失败，也不让重试流量压垮存活节点**。
- ③ 的精确数值由确定的顺序逻辑与浮点运算决定；若改动轮询、预算顺序或请求数，数值会变，因此 demo 只打印关系供观察（重试次数 < 无预算对照、预算耗尽、恢复回补 +2.00），不做断言校验。

## 运行

只监听 `127.0.0.1` 临时端口，无三方依赖，需要 Python 3.11+；本机用 quant311（`/d/ProgramData/anaconda3/envs/quant311/python.exe`，Python 3.11.18）验证通过。运行结束自动停止线程与服务，无需人工输入。

```bash
  # 在仓库根目录 pycookbook/ 下执行（Git Bash）
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"

"$PY" 11_projects/02_bep_gateway_arch_demo/03_gateway/01_load_balance_busy_skip.py
"$PY" 11_projects/02_bep_gateway_arch_demo/03_gateway/02_failover_retry_budget.py

  # 或进入本目录后运行
cd 11_projects/02_bep_gateway_arch_demo/03_gateway
"$PY" 01_load_balance_busy_skip.py
"$PY" 02_failover_retry_budget.py
```

- 两个脚本启动时把 stdout / stderr 统一为 UTF-8（Windows 下重定向到文件或管道时中文不乱码）；关闭了 `BaseHTTPRequestHandler` 的默认访问日志。
- 无需命令行参数；`"$PY" 01_load_balance_busy_skip.py --help` 或 `"$PY" 02_failover_retry_budget.py --help` 查看脚本说明。
- 两个脚本不内置校验项、不使用 `assert`：按 ①②③④ 打印结果行与一句结论，运行结束自动清理服务并以退出码 0 结束（运行异常时退出码非 0）。
- 本机实测耗时：01 约 2 秒；02 约 2 秒。02 的 dead 节点收到请求直接断连（不再触发 Windows connect 超时），slow 节点虽处理 1.0s，网关 0.3s 超时即返回 504；02 清理阶段逐个 `shutdown()` 节点服务，每次最多等一个默认 `serve_forever` 轮询间隔（0.5s）。

## 对应真实项目

表中文件路径均相对 `quant.core.frame/`：

| 本 demo / 机制 | 文件 | 符号与行为 |
|---|---|---|
| 轮询 + 跳过 busy / exclude | `core/server/proxy.py` | `CBackendServerManager.get_next_backtest_server`：`curr_ser_offset` 轮询，跳过 `exclude` 与 `check_server_is_busy()`；`CBackendServer.check_server_is_busy`：`calc_req_count >= request_load_capacity` |
| 在途计数 +1 / -1 | `core/server/proxy.py` | `CBackendServer.forward(..., count_load=...)`：`count_load=True` 时 `calc_req_count += 1`，`finally` 减回；`BacktestForwardProxy` 显式传 True，`BacktestForwardProxyNoMetrics` 恒 False |
| 路由分池与是否计数 | `core/server/proxy.py` | `CWebProxyApp.create_app` 末尾路由表（顺序敏感）：`/api/quant/backtest_param/.*`、`etf_allocation_weight`、`change_log` 排在 `/api/quant/backtest/.*` 之前；`/api/cache/raw/(.*)` 排在 `/api/cache/([^/]+)` 之前 |
| 504 / 502 映射与健康信号 | `core/server/proxy.py` | `CBackendServer.proxy_request`：Tornado `HTTPError` 有 `response` → 原样透传；无 `response` 且 `e.code == 599` → 504 + `set_need_check_heartbeat()`；`asyncio.TimeoutError` → 504（不置标志）；其他异常 → 502 |
| 重试主循环 | `core/server/proxy.py` | `BacktestForwardProxy._do_forward`：`max_attempts`、`tried` 集合、`status_code == 504` 重试、`sm.refill_retry_budget()`、失败统计与写回响应 |
| 重试预算令牌桶 | `core/server/proxy.py` | `CBackendServerManager.try_consume_retry_budget` / `refill_retry_budget` / `retry_budget_max=100.0` / `retry_budget_token_ratio=0.1`；注释说明只在 Tornado 单线程事件循环访问、不加锁 |
| 网关拉取节点列表 | `core/server/proxy.py` | `CBackendServerManager._update_servers_from_config_centers`：gateway 模式 `WorkFunc` 每 `health_check_interval = heartbeat_interval / 2`（默认 5s）GET 列表（5s 超时），跳过 `proxy`，差量增删本地 `server_map` |
| 健康检查摘除 | `core/server/proxy.py` | `_health_check_servers` / `_check_server_health` / `_remove_server`：config_center 模式执行；`now - active_time < heartbeat_interval` 跳过，否则 GET `/health`（3s 超时），失败摘除 |
| 网关自注册 | `core/server/proxy.py`、`quant.public/nquant/qbase/common/biz_util.py` | gateway 以 `server_type="proxy"` 跑 `CServerRegistExecuter`，供 be_center 的 `/metrics` 聚合（`METRICS_SERVER_TYPES=("backtest","proxy")`）、健康检查与 `/api/status`；gateway 拉列表时跳过 proxy，避免自引用 |

**demo 与真实代码的差异（教学简化）**：

- 节点与网关都在同一进程的线程里，地址为 `127.0.0.1` 临时端口；节点不做真实回测，无 C++ 引擎与真实行情。
- 01 的 `MiniBep` 是线程内 HTTP 服务；02 的 `MiniBep` 是进程内转发器（直接调用 `forward` 并返回过程对象，便于打印 `attempts` / `tried` / 预算），后端仍是真实 HTTP 服务：slow 真实经历 0.3s 请求超时，dead 通过节点模式在收到请求时直接断开连接，真实经历连接失败。02 未包含真实代码的 502 兜底分支。
- 01 的 cache 路由简化为“选一个 `cache_update` 节点”；真实 `CacheForward` 广播到全部 `cache_update`，`CacheForwardDirect` / `CacheRawForward` 单节点转发；并且部署里的 nginx 把 `/api/read_from_cache`、`/api/cache/raw/` 直连 `cms:8070`，外部主路径并不经过 bep。
- 两个 demo 的网关节点列表在启动时固定，不向 be_center 刷新；02 不自动摘除 dead 节点（保留注册数 3，恢复时把模式切回 `ok`）；01 的 `pick` 未接重试，02 的 `pick` 未演示容量差异。
- 真实 gateway 在 Swarm 里以 `global` 模式部署（多实例）；`calc_req_count`、`curr_ser_offset`、`retry_budget` 都是**每个 bep 进程各自的本地状态**，nginx 转发到服务名 `bep:8080` 经 VIP 随机落到某一台——限流与预算不是全局配额。

## 与 nginx 的对比：能做什么、不能做什么

### 项目里的 nginx 实际在做什么

以下是仓库模板 `deploy/nginx/nginx.conf` 的**静态阅读**结果（未启动 nginx 实测）：

- 上游全部用变量：`set $upstream_bep bep:8080;`（以及 `be_center:8060`、`cms:8070`、`t0_ics:8072`、`test_condition_service:10071`），配合 `resolver 127.0.0.11 valid=15s` 走 Swarm 内置 DNS；**没有 `upstream {}` 块、没有 `max_fails` / `fail_timeout`、没有 `proxy_next_upstream`、没有主动健康检查**。
- 转发到 `bep:8080` 的是 Swarm 服务名（VIP），每次由 Swarm 随机选一台 bep；bep 本地再按自己的节点列表与状态选 bes。

| location | 转发到 | `proxy_read_timeout` | 说明 |
|---|---|---|---|
| `= /api/register_server` | 直接 403 | — | 外部禁止注册；部分线上归档配置缺少此 location，上线前需核对实际配置 |
| `/api/backtest/condition_choose_stock`、`_simple`、`/api/quant/backtest` | `bep:8080` | 60s | connect / send 5s |
| `/api/quote/reload` | `bep:8080` | 300s | 控制面长操作，connect / send 30s |
| `/api`（默认前缀） | `bep:8080` | 未显式设置 → nginx 默认 60s | 其余 `/api/*`，包括 `/api/status`、`/api/quant/*`、`/api/bes/*`，以及未单独列出的 bep 控制面路由 |
| `/api/t0_index_calc` | `t0_ics:8072` | 300s | 券商机房不部署 `t0_ics`，该 location 在券商是死配置 |
| `/api/read_from_cache`、`/api/cache/raw/` | `cms:8070` | 300s | 绕过 bep；`/api/cache/raw/` 关闭 buffering 做流式透传 |
| `/config_center`、`/metrics` | `be_center:8060` | 未显式设置 → 默认 60s | 控制面与聚合入口 |
| `/test_condition` | `test_condition_service:10071` | 未显式设置 → 默认 60s | 独立条件服务 |
| `/download` | 静态目录 `/home/data/download` | — | `alias` + `autoindex` |
| `/health`、`/api/bes/*` 等 | 不经 nginx 直连或经 `/api` → bep | — | `/health` 不经过 nginx；`/api/bes/*` 会落到默认 `/api` → bep |

### nginx 能做的 / 不能做的

下表“原生 nginx”列为通用能力说明；**未在本机实测**（本机 quant311 与 base 环境均未安装 nginx），具体语义与默认值以实际使用的 nginx 版本文档为准。

| 能力 | 原生 nginx（OSS） | 项目中的实际情况 / 与 bep 的关系 |
|---|---|---|
| 按路径分流到不同服务 | 能：`location` + `proxy_pass` | 项目 nginx 已经在做（`/api/*`→bep、`/config_center`→be_center、`/api/read_from_cache`→cms 等）；bep 只接管 `/api/*` 中需要按角色池与业务负载选节点的部分 |
| 静态 upstream 负载均衡 | 能：轮询（默认）、`least_conn`、`ip_hash`、权重 | 项目 nginx 未配置 `upstream`，直接转发到 Swarm 服务 VIP；备选 `least_conn` 只看活动连接数，不区分请求轻重 |
| 被动健康检查 | 能：`max_fails` / `fail_timeout`（请求失败计数摘除） | 项目 nginx 未配置；后端健康由 be_center 主动 GET `/health` 摘除 |
| 主动健康检查 | 不能：原生 OSS 无内置主动探活，需要 NGINX Plus、OpenResty / Lua 或第三方模块 | `_check_server_health` 每 ~5s 巡检，心跳未过期跳过，`/health` 3s 超时 |
| 失败重试 | 能做通用重试：`proxy_next_upstream`（可含 `http_504`；POST 等非幂等请求需显式加 `non_idempotent` 才会重试）、`proxy_next_upstream_tries` | bep 自己实现：只对 504、每请求排除已试节点、总尝试次数受 `max_retries` 与注册节点数约束 |
| 跨请求的重试预算（令牌桶） | 不能：原生配置只有单请求维度的尝试上限，没有跨请求全局配额 | `retry_budget_max=100.0` / `retry_budget_token_ratio=0.1`；故障期间持续消耗、恢复期回填 |
| 按业务在途容量分流 + 全忙 503 | 不能：`least_conn` 不知道节点容量，也不知道哪个请求是重计算 | `calc_req_count` / `request_load_capacity`，`>=` 视为 busy，全忙回业务约定的 503 `backend server busy` |
| 动态角色池 + 服务发现 | 静态配置不能；需 Consul / Nacos / 云 LB / K8s 等发现机制配合模板渲染或 reload，或换 OpenResty / Envoy 等动态上游 | bep 每 ~5s 从 be_center 拉列表，按 `server_type` 分 `backtest` / `cache_update` 等池 |
| 广播 / 栅栏 / 推送扇出 | 不能：原生无法做“等全部 cms 完成再通知全部 bes”这类状态机；需 Lua / 自定义服务 / MQ | reload 栅栏、`/api/push_index`、`/api/bes/*` 在 be_center / bep 的 handler 里（见 [04_control_plane/](../04_control_plane/README.md)） |
| 状态 / metrics 聚合、日志门面 | 聚合与按节点转发日志需另写服务；nginx 自身只能代理或列目录 | `/api/status`、`/metrics` 聚合、`/api/logs/*` 都在 be_center / bep |
| TLS / 静态文件 / 普通限流 | 能：`ssl`、`alias`、`gzip`、`limit_req`、`client_max_body_size`、超时 / 缓冲 | 项目 nginx 做 gzip、安全响应头、50m 上传限制、`/download` 静态目录、超时与流式；TLS 由外围 CDN / 网关承担（归档显示，未实测） |

**nginx 能做到的最接近配置（示例，未在本机实测）**：

```nginx
upstream bes_pool {
    least_conn;
    server 10.0.0.11:8081 max_fails=2 fail_timeout=10s;
    server 10.0.0.12:8081 max_fails=2 fail_timeout=10s;
}

location /api/quant/backtest/ {
    proxy_pass http://bes_pool;
    # 对 POST 等非幂等请求，默认不会换节点重试；需显式 non_idempotent 才尝试重试
    proxy_next_upstream error timeout http_504 non_idempotent;
    proxy_connect_timeout 3s;
    proxy_read_timeout 30s;
}
```

即使写成这样，仍然缺三样业务语义：① 在途容量感知（核心回测与轻量参数查询被同等对待，也不知道每个节点的容量）；② 跨请求令牌桶（故障时重试放大不受全局约束）；③ 从注册信息动态维护角色池与容量（静态 `upstream` 要人工或模板维护）。把这些做进 nginx 需要 OpenResty / Lua 或自写模块——本质上是在 nginx 里重写一遍 bep。

反过来，如果需求只是“多机静态部署 + 按连接数分流 + 通用重试 + TLS / 静态文件”，上面的 nginx 配置就够了，**不需要自研网关**。完整判断见 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md)。

## 精确口径：错误码、重试与超时链

### 错误码与是否重试

| 结果 | 产生位置 | 是否换节点重试 | 说明 |
|---|---|---|---|
| 504 | 网关转发层：连接失败、`connect_timeout=3`、`request_timeout=30`（Tornado `HTTPError` 599）；外层 `wait_for` 33s 超时（`asyncio.TimeoutError`）；或后端自己返回 HTTP 504 原样透传 | 是（满足次数与预算时） | 重试条件只看 `status_code == 504`，不区分 504 来源 |
| 502 | 网关 `proxy_request` 其他异常（`forward` 还有兜底 502） | 否 | 直接回客户端；统计记失败 |
| 503 | 网关侧无可用后端：全忙 `backend server busy` 或没有节点 `No available backend servers` | 否（网关自身不重试） | 统计记失败 |
| 200 + `{"status": -1, ...}` | 后端业务错误（包括任务在队列中等待超过 25s 出队时过期） | 否 | 原样透传；网关不解析业务 `status` |
| 后端其他 HTTP 状态（如 500、503） | 后端 | 否 | 原样透传；真实统计里只有 502 / 504 / 网关 503 记失败，后端 500 / 503 落入“其余成功” |

### 重试与令牌桶规则

- `max_attempts = max(1, min(max_retries, backtest_server_count))`，真实 `CWebProxyApp.max_retries = 3`：**含首次最多 3 次尝试，即最多重试 2 次**，不是“重试 3 次”；当注册的 backtest 节点少于 3 个时按节点数封顶（只剩 1 个节点时尝试 1 次，不重试）。
- 每个请求用 `tried` 记录已尝试的 `server_url`，`get_next_backtest_server(exclude=tried)` 跳过已试节点；`backtest_server_count` 是注册数而非存活数，dead 节点在健康检查摘除前仍参与计数与轮询（但会被 `tried` 在同一次请求内排除）。
- 重试条件完全等价于：`status_code == 504 and attempt + 1 < max_attempts and try_consume_retry_budget()`。没有退避与间隔；请求级的 `request_interval` 是控制面扇出的参数，不用于单请求重试。
- 令牌桶：初始满值、上限 100.0；每次重试预扣 1.0（不足 1.0 拒绝重试）；**只有最终写回客户端的那次响应**才调用 `refill_retry_budget()` 回填 0.1（含业务错误、后端 500、最终 504 或 502）；因重试 `continue` 的中间 504 不回填。设计目标是稳态下重试请求占比不超过 `token_ratio`（0.1）。
- 真实代码在循环末尾保留“所有尝试都失败 → 503”兜底分支；在当前 `continue` 条件下不可达：最后一次尝试不可能 `continue`，重试耗尽时返回的是最后一次 504。本 demo 删去了这个不可达兜底，循环最后一次尝试必然返回最终响应。

### 超时链（nginx → bep → bes）

| 层级 | 超时 | 依据 | 触发时的表现 |
|---|---|---|---|
| nginx 读超时 | 60s（部分 300s） | `deploy/nginx/nginx.conf`：选股 / 回测 60s；`/api/quote/reload`、`/api/t0_index_calc`、`/api/read_from_cache`、`/api/cache/raw/` 300s；其余 `/api/*` 走 nginx 默认 60s | 可能先于 bep 的完整重试链断开连接；bep 侧可能仍在继续重试 |
| bep 连接超时 | 3s | `CBackendServer.proxy_request`：`connect_timeout=3` | 3s 未建连 → Tornado 599 → 504 + `set_need_check_heartbeat()` → 可重试 |
| bep 单次请求 | 30s；外层 `wait_for` 33s | `CBackendServer.forward` 默认 `request_timeout=30`；`proxy_request` 外层 `asyncio.wait_for(..., timeout=request_timeout+3.0)` | 30s 内无响应 → Tornado 599 → 504 + 置标志（可重试）；外层 33s 才超时 → `asyncio.TimeoutError` → 504（不置标志，同样可重试） |
| bep 总尝试 | 最多 `min(3, 注册 backtest 数)` 次，串行 | `BacktestForwardProxy._do_forward` | 每次约 30s（外层兜底 33s），3 次尝试最坏可接近 99s，超过 nginx 的 60s：nginx 可能先回 504，而 bep 仍在后台重试 |
| bes 任务过期 | 25s（**出队时**检查） | `CBacktestTask.task_expire_interval = 25`、`is_expired()`；`CBacktestExecuter.WorkFunc` 从 `task_queue` 取出任务后检查 | 任务在队列里等待超过 25s 才被取出 → `asyncio.TimeoutError` → handler 返回 **HTTP 200** + `{"status": -1, "msg": "Task timeout: ...", "data": {}}`；bep 视为普通业务响应，不重试 |
| bes 等待结果 | `wait_result(timeout=3000)` | 业务 handler 显式传 3000（方法默认 300） | 只约束 handler 等 future；任务出队后若执行本身超过 30s，bep 的 30s 超时会先触发 504 并可能换节点重试（原 bes 侧任务可能仍在执行） |

```text
nginx 60s（部分 location 300s）
  └─ bep 单次尝试：connect 3s / request 30s / 外层 wait_for 33s；最多 3 次尝试（串行，无退避）
       └─ bes：入队 → 出队时检查「排队 > 25s」（过期 → HTTP 200 + status=-1，不重试）
               → 执行（没有 25s 执行上限；执行超过 30s 会被 bep 判 504 并可能重试）
```

三条容易记错的口径（与旧文档 / 简化说法的差异）：

- “最多重试 3 次”不准确：`max_retries=3` 是含首次的总尝试上限，即最多重试 2 次，且受节点数与预算进一步限制。
- “排队超过 25s 就过期”要限定为**出队时检查**：25s 不是入队计时器，也不是执行超时上限；任务出队前一直留在无界的 `task_queue` 中。
- “慢请求都不重试”不准确：重试只看返回状态码是否为 504。后端执行本身超过 30s 会产生 504 并被重试；而排队超过 25s 的业务超时返回 HTTP 200 + `status:-1`，不重试。

### `need_health_check` 的准确含义

- `CBackendServer.proxy_request` 在 Tornado `HTTPError` 无 `response` 且 `e.code == 599`（连接失败 / 请求超时）时调用 `set_need_check_heartbeat()`；外层 `asyncio.TimeoutError` 分支不调用。
- `CBackendServerManager.WorkFunc` 的等待以 1s 为步进，发现 `need_check_heartbeat` 就提前跳出：config_center 模式执行 `_health_check_servers()`（立即探活）；gateway 模式执行 `_update_servers_from_config_centers()`（加速下一轮列表拉取，**不是**自己探活）。
- 本 demo 的 `need_health_check=True` 表示“这次失败应促使管理循环尽快工作”；节点的实际摘除仍由 be_center 的健康检查完成（见 [02_registry/](../02_registry/README.md)）。

## 注意事项

- **业务负载是业务语义**：`calc_req_count` 不是 TCP 连接数，而是网关记录的在途核心回测请求数。只有命中 `BacktestForwardProxy` 的路由才 `count_load=True`；`BacktestForwardProxyNoMetrics` 的路由不计数、不占负载，但**仍会跳过 busy 节点**——容量打满时轻量参数 / 状态查询也可能 503（真实代码行为）。真实 `request_load_capacity` 由 `CServerRegistExecuter` 注册时写死 100，不由 CLI 配置；本 demo 的容量可调只是为演示。
- **bes 侧没有队列上限与背压**：`task_queue` 是无界 `Queue()`，没有排队上限与立即拒绝；25s 过期只在出队时检查；`/health` 恒返回 healthy，不反映数据是否加载或日期是否就绪。过载保护主要靠 bep 的 busy → 503 准入，这是“为什么 ingress 需要业务语义”的正面论据，也是“为什么标准 LB 不够”的原因。
- **`be_center 不在请求热路径上` 的边界**：单次业务请求只读 gateway 本地列表，不查询 be_center；但 gateway 约每 5s 从 be_center 拉一次列表。当前 `_update_servers_from_config_centers` 把所有 center 的返回取并集；当所有 center 都拿不到有效列表（不可达 / HTTP 非 200 / `status != 0` / 空列表）时并集为空，会把本地 `server_map` / `backtest_servers` 清空，之后请求 503 `No available backend servers`（没有 last-good 保护；多 center 时单台失败也会移除该台独有的节点）。本 demo 用固定本地列表，不模拟这条刷新路径；完整说明与事实校正放在 [02_registry/README.md](../02_registry/README.md) 与 [00_design/](../00_design/README.md)。
- **每台 bep 的限流与预算是本地状态**：`calc_req_count`、`curr_ser_offset`、`retry_budget` 都在进程内内存里，无锁是因为 Tornado 单线程事件循环。真实 bep 为多实例（Swarm `global`），nginx 到 `bep:8080` 是 VIP 随机；多实例时每台各有自己的在途计数、轮询起点与令牌桶，不存在全局配额。
- **dead 节点摘除节奏**：注册心跳默认 10s；健康检查约 5s 一轮，且只对 `active_time` 超过 `heartbeat_interval`（10s）的节点 GET `/health`（3s 超时）。节点死亡到被摘除大约在 10~18s 量级（按代码与配置静态推断，未在 Swarm 实测）；期间请求仍可能选中它，表现为 504、重试或（预算不足时）快速 504。`05_full_system` 的 gateway 保留 last-good 列表，属于教学改进，不是真实代码现状。
- **鉴权与路由白名单**：真实控制面 Basic 鉴权只覆盖 `AUTH_EXACT_PATHS` 的 8 个路径与 `/api/logs/` 前缀；`/api/bes/*`、`/api/cache/*` 等通用转发路由不在鉴权范围，且 bes / cms 自身无鉴权，可能借这些路由触达 reload / update_all 等受保护操作。自研网关若把“统一鉴权”当目标，必须同时做路由与方法白名单，否则反而引入旁路（细节见 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md)）。本模块文档与 demo 不包含任何凭据。
- **未实测声明**：本目录两个 demo 已用 quant311 在 Windows 本机实际运行；`quant.core.frame` 的 nginx 路由、超时、重试参数来自源码与配置的静态核对，未启动 nginx / Swarm 实测；nginx 通用能力、K8s、Consul、Envoy 等为通用说明，未在本机实测。

## 相关链接

| 资源 | 内容 |
|---|---|
| [01_load_balance_busy_skip.py](01_load_balance_busy_skip.py) | 阶段 3 demo 1：按在途容量分流、busy 跳过、角色路由、计数 vs 不计数路由 |
| [02_failover_retry_budget.py](02_failover_retry_budget.py) | 阶段 3 demo 2：504 换节点重试、业务错误不重试、令牌桶压制与恢复 |
| [../README.md](../README.md) | 模块总览：结论速览、学习路线、术语表、常见问题 |
| [../01_no_bep/README.md](../01_no_bep/README.md) | 阶段 1：没有 bep 的常规部署（单进程 / 多 worker / 静态 upstream） |
| [../02_registry/README.md](../02_registry/README.md) | 上一阶段：心跳注册、拉取列表、健康检查摘除 |
| [../04_control_plane/README.md](../04_control_plane/README.md) | 下一阶段：reload 栅栏、04:00 兜底、状态 / metrics 聚合 |
| [../00_design/README.md](../00_design/README.md) | 设计文档导航：架构拆解与需求映射、决策指南、事实校正 |
| [../00_design/20261221_02_需要bep吗_决策指南.md](../00_design/20261221_02_需要bep吗_决策指南.md) | 什么时候需要 / 不需要自研网关、避坑清单与自测题 |
