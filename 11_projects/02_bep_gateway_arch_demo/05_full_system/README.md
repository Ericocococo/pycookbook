# 05 全系统：把 nginx → bep → bes（配套 be_center + cms）装进一个可运行 mini 系统

> 阶段 5（L3 系统② / 由浅入深的综合练习）：把 L1–L3 学过的常规服务、注册发现、网关转发、控制面装进一个端到端 mini 系统；先跑通，再回头读 00_design 复盘。下一阶段 [06_decision/](../06_decision/README.md) 做决策与自测。

## 用途

前面几阶段分别学了服务发现、网关转发、控制面协调；本目录把它们装进一个端到端 mini 系统，一条命令跑通 8 个场景：

- **入口** `StaticEntry`（模拟 nginx）只做按路径的静态分流：`/config_center` 与 `/metrics` → be_center，其余 `/api*` → bep；注册接口 `/api/register_server` 直接 403；`/health` 与未匹配路径返回 404（真实 nginx 没有对应 location）。
- **网关** `Gateway`（模拟 bep，业务代理网关）启动时以 `server_type="proxy"` 自注册，后台拉取服务列表并跳过 proxy，轮询选 backtest 节点，保留 504 换节点重试与 exclude 逻辑，提供 `/api/status` 聚合、`/api/bes/<path>` 广播、`/api/quote/reload` 全量重载广播与自身 `/metrics`。
- **注册中心** `RegistryCenter`（模拟 be_center）维护注册表、心跳超时与 `GET /health` 摘除，提供 reload 栅栏、T0 `push_index` 扇出和 `/metrics` 聚合。
- **业务节点** `BackendNode`（bes，`role=backtest`；cms，`role=cache_update`）只负责自己的 handler：计算、状态、行情更新/重载、接收 T0 推送与 Prometheus 指标；业务代码不在网关里。
- 对应真实项目 `quant.core.frame` 的部署形态：`nginx → bep → bes`（配套 be_center 注册 / 控制面）。`bep` 与 `be_center` 同源（同一份 `bin/be_proxy.py`），但部署为独立服务 / 进程 / 端口（bep 8080 带 `-c`，be_center 8060 不带 `-c`），`be_center` 不在请求热路径上。

学完本阶段应能回答：一次外部请求经过哪些组件、各自负责什么；节点掉线后谁摘除、谁刷新；夜间栅栏为什么必须等全部存活 cms；停掉 be_center 后哪些能力还在、哪些暂停；`/api/status` 与 `/metrics` 的成员边界为什么不同。

## 架构图

```text
客户端 / 运维 / CDN
  │
  ▼
StaticEntry（模拟 nginx，按路径静态分流）
  ├─ = /api/register_server ─────────────► 403（不转发）
  ├─ /config_center/*、/metrics ─────────► RegistryCenter（be_center）
  ├─ /health 与其它未匹配路径 ───────────► 404（真实 nginx 无对应 location）
  └─ 其余 /api* ─────────────────────────► Gateway（bep）
                                              │ 轮询选 bes、504 换节点重试、聚合/广播
                                              ├──────────────► bes.node-hq-1:8081（backtest）
                                              ├──────────────► bes.node-hq-2:8081（backtest，场景 ④ 下线）
                                              ├──────────────► bes.node-hq-3:8081（backtest）
                                              └──────────────► bes.node-hq-4:8081（backtest，场景 ⑦ 上线）

Gateway ── 每 0.3s 拉列表 + 启动时自注册 proxy ──► RegistryCenter
bes × 3、cms × 2、bep ── 每 0.4s 注册/续约 ──► RegistryCenter
cms × 2 ── 栅栏上报（2 台都上报才触发全部存活 bes update_daily）──► RegistryCenter
下载方 cms ── POST /api/push_index ──► RegistryCenter ── 扇出 /api/push/parquet ──► 全部存活 bes
RegistryCenter ── 后台健康检查（active_time 超 1.0s 后 GET /health，失败摘除）
```

- `RegistryCenter` 的注册表里只有 `bes`（backtest）、`cms`（cache_update）与 `bep`（proxy）；`Gateway` 拉列表时跳过 `proxy` 类型，所以网关本地列表是 3 台 bes + 2 台 cms。分析基线：`quant.core.frame` 的 `dev_5.03` 分支（HEAD `1f6e0d02`，2026-12-16，2026-12-21 查阅）白名单也是这三类；其他分支（`master` / `dev` / `inst_rank`，自 `65e2baf8` 起）另含 `actuator_cms`（仅用于状态 / 日志，不进转发池与 reload 栅栏），本 demo 按基线三类演示。
- 真实项目里 nginx 没有 `upstream` 块，也没有 `/health` location：`deploy/nginx/nginx.conf` 通过 `set $upstream_bep bep:8080;` 等变量 `proxy_pass` 到 Swarm 服务名（VIP），`resolver 127.0.0.11 valid=15s` 运行时解析；各节点健康检查直连自身端口（`GET {server_url}/health`），不经入口。按路径分流之外，真正的节点选择、在途负载、重试与聚合都在 bep / be_center 内完成。

## 文件与运行

压缩后为 3 个 Python 文件，共 699 行（原 6 个文件约 3,070 行）；每个文件内部用 section 注释分隔角色。

| 文件 | 角色 | 内容 |
|---|---|---|
| [common.py](common.py) | 公共底座 | `force_utf8_stdio`（UTF-8 stdio）<br>`ThreadedHTTPServer`、`JsonHandler`（静音日志、JSON/文本响应、读 body）<br>`HttpResult`、`http` / `http_get` / `http_post`（绕开系统代理、超时、`connect` / `timeout` / `other` 错误归类）<br>`wait_until` |
| [mini_system.py](mini_system.py) | 四个逻辑角色 | 公共工具：`ok` / `err` / `decode` / `relabel` / `query_value`、`start_server` / `stop_server` / `make_handler` / `start_heartbeat`<br>`BackendNode`（bes / cms）<br>`RegistryCenter`（be_center）<br>`Gateway`（bep）<br>`StaticEntry`（模拟 nginx） |
| [run_demo.py](run_demo.py) | 演示编排 | 启动 center、3 台 bes、2 台 cms、gateway、entry（8 个逻辑服务）→ 按 ①–⑧ 顺序执行 8 个场景 → 16 项关键检查 → `finally` 清理全部服务与线程；支持 `--help` |

只用标准库，Python 3.11 兼容（全模块统一用 quant311 或任意 Python 3.11+；裸 `python` 在 Windows 上可能是 Store 存根）。以下命令在 Git Bash 执行（从仓库根目录 `pycookbook/`）：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"   # 或任意 Python 3.11+

# 方式一：进入目录后运行（已在 05_full_system/ 时跳过 cd 这行）
cd 11_projects/02_bep_gateway_arch_demo/05_full_system
"$PY" run_demo.py
"$PY" run_demo.py --help

# 方式二：在仓库根目录不 cd，直接按脚本路径运行
"$PY" 11_projects/02_bep_gateway_arch_demo/05_full_system/run_demo.py
```

全部节点绑定 `127.0.0.1` 临时端口（端口每次随机），场景跑完退出码 0；若有检查失败会打印失败项并返回 1。实测单次总耗时约 4.8–5.6 秒，低于 20 秒预算。`--help` 只打印参数说明后退出，不启动节点。

## 演示场景

按 ① → ⑧ 顺序执行，共 16 项 `[通过]` / `[失败]` 检查（不是 `assert`，全部场景结束后汇总；失败不影响其余场景展示）。

| 顺序 | 场景 | 发生了什么 | 关键结果 |
|---|---|---|---|
| ① | 入口与转发 | 经 entry 发 6 次 `POST /api/quant/backtest/condition_choose_stock`；再发 `GET entry/health` 与 `POST entry/api/register_server` | 6 次全部 200 且 3 台 bes 各 2 次；`/health` 返回 404；注册请求 entry 直接 403，不转发 |
| ② | 状态聚合 | `GET entry/api/status`；`GET entry/api/bes/status/quote` | 聚合 5 个节点（3 bes + 2 cms，不含 bep 自身）；广播映射为每台 bes 的 `/api/status/quote`，`quote_max_date` 均为 `2026-12-18` |
| ③ | metrics 聚合 | `GET entry/metrics`（entry 转给 center） | 4 个 `up` 目标（3 bes + 1 bep）；样本注入 `instance=node_id` 与 `server_type`；HELP/TYPE 按 metric 名去重；cms 不出现 |
| ④ | 节点掉线 | 停 `bes-2`，等 center 健康检查摘除与 gateway 刷新，再发 6 次请求并查 `/api/status` | 实测约 1.7 秒摘除；6 次请求全 200 且只落剩余 2 台；状态聚合节点数变 4 |
| ⑤ | 夜间 reload 栅栏 | cms-1 上报 → cms-2 上报 → cms-1 重复上报 | 第一台 `triggered=False`、pending 含 cms-2；第二台 `triggered=True`；存活 bes 的 `last_update_date` / `quote_max_date` 推进到 `2026-12-21`；已下线 bes-2 未被改写；重复上报不重复触发 |
| ⑥ | T0 推送扇出 | 模拟下载方 cms 直连 center `POST /api/push_index?kind=index&date=20261221`（`X-Updated-At` + 25 字节 body） | 扇出到 2 台存活 bes 的 `/api/push/parquet`；bes 记录 `kind` / `date` / `bytes=25` / `updated_at`；已下线 bes-2 不在扇出范围 |
| ⑦ | 新节点上线 | 启动 `bes-4` 并注册，发 4 次请求并查状态与注册表 | 实测约 0.27 秒被 center 收录并被 gateway 发现；4 次请求覆盖 3 台在线 bes（含新节点）；状态节点数变 5；注册表 3 backtest + 2 cache_update + 1 proxy |
| ⑧ | 注册中心不在热路径 | 停 center，等 gateway 拉取失败两轮，再发 2 次请求，并模拟新节点向已停 center 注册 | gateway 本地列表保留 3 台（last-good），2 次转发仍 200；新节点注册失败（`status=None`，发现链路暂停） |

`/api/status` 与 `/metrics` 的覆盖范围不同：`/api/status`（经 nginx `/api` → bep）由网关遍历本地 `server_map`，包含 `backtest` + `cache_update`（以及已注册的其他非 proxy 类型，如其他分支的 `actuator_cms`）；不含 bep 自身 / be_center / t0_ics / test_condition。本 demo 只注册 bes + cms。`/metrics`（经 nginx → be_center）只聚合 `backtest` + `proxy`，不含 cms / cms_syncer / 其他分支的 `actuator_cms` / t0_ics / test_condition。

场景 ⑧ 的边界要讲清：**本 demo 的 gateway 在拉取失败、空列表或响应形状非法时保留 last-good 列表**。`_pull_once` 要求 HTTP 200、JSON 对象且 `status == 0`、`data.servers` 为非空列表；逐条跳过 `proxy` 与非 `http(s)` 的 `server_url`，条目不是对象、字段类型异常或没有可用条目时按整轮失败处理。真实 `core/server/proxy.py` 的 `CBackendServerManager._update_servers_from_config_centers` 在全部 config_center 不可达、HTTP 非 200、`status != 0` 或返回空列表（无有效结果）时会清空本地后端列表；下一轮拉取失败后返回 503 `No available backend servers`（连接被拒很快；请求超时则最多再加 5s）。请求热路径确实不经过 be_center，但“center 宕机不影响存量转发”只在拉取成功且列表非空、或做了 last-good 降级时才成立；生产应在拉取失败时保留旧列表。详见 [00_design/](../00_design/) 与 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md)。

## 对应真实项目（quant.core.frame）

| 本 demo（mini_system.py / common.py） | 真实文件与符号 | 真实语义 / 与 demo 的差异 |
|---|---|---|
| `StaticEntry` | `deploy/nginx/nginx.conf`：`location = /api/register_server`、`location /api`、`location /config_center`、`location /metrics` | 真实 nginx 无 `/health` location（健康检查直连各节点端口），demo 对 `/health` 返回 404<br>真实还有 `/api/t0_index_calc`、`/api/read_from_cache`、`/api/cache/raw/`、`/test_condition`、`/download` 等旁路与 60s / 300s 超时、流式关闭缓冲<br>demo 仅实现 GET / POST，PUT / PATCH / DELETE / OPTIONS 返回 405，HEAD 由标准库返回 501；不模拟 TLS / 静态 / 限流<br>教学简化：demo 的 gateway 未实现 be_center 控制面路由，`/api/push_index`、`/config_center/reload_barrier` 等由调用方直连 center；真实 bep / be_center 同源共享路由表 |
| `Gateway`（`_pull_once` / `_forward` / `_aggregate_status` / `_fanout`） | `core/server/proxy.py`：`CQuantProxyServer`、`CWebProxyApp.create_app`、`CBackendServerManager`、`BacktestForwardProxy._do_forward`、`BackendStatusProxy`、`BesBroadcastProxy`、`QuoteReloadProxy` | 真实是 Tornado 单协程事件循环 + `AsyncHTTPClient`，转发超时 30s、connect_timeout 3s、拉取间隔 5s、`/api/status` 每节点 3s；demo 用线程 + 轮询，时间压到亚秒级<br>demo 保留 last-good、轮询、504 换节点重试与 exclude；省略 busy 限流、重试预算令牌桶、`need_check_heartbeat` 早唤醒、daily reload 模式、`/api/status` 的 `date` 透传与顶层 `stats`、`/api/bes/<path>` 的路径合法性校验；广播不转发请求头<br>`/api/quote/reload` 简化为向全部 backtest 广播全量 reload |
| `RegistryCenter` 注册 / 发现 | `RegisterServerHandler`、`QueryServerListHandler`、`CBackendServerManager.register_server` / `_health_check_servers` / `_remove_server`、`is_internal_server_host` | 真实 `server_type` 白名单按基线三类（`backtest` / `cache_update` / `proxy`；其他分支 `master` / `dev` / `inst_rank` 自 `65e2baf8` 起另含 `actuator_cms`，仅状态 / 日志，不进转发池与栅栏，demo 按基线）；`server_port` 必填且为 1–65535 整数；`server_host` 仅内网 / 回环 IP 字面量；类型变更默认忽略<br>真实心跳 10s、健康检查 5s、探活超时 3s，demo 为 0.4s / 0.25s / 1.0s 阈值 / 0.5s<br>demo 简化：省略类型白名单 / 端口 / 内网 IP / 协议 / `node_id` 字符校验；首次注册类型生效；`node_id` 缺省回退 URL；探活失败即摘除，不做探活期间新心跳的二次比对 |
| `RegistryCenter` 栅栏与推送 | `CReloadBarrier`、`CBackendServerManager.report_reload_done`、`PushIndexHandler`、`push_index_to_backtest_servers` | 真实 `CReloadBarrier` 先置 `triggered=True` 再同步 `await` 全量 `update_daily` 扇出；`live` 集合包含所有注册为 `cache_update` 的节点（包括带 `-siu` 的 cms_syncer）；`server_port` 字段未使用；payload `node_id` 缺省回退源 IP<br>demo 保留跨天重置、全部 live cms 集齐才触发、已触发不重复；省略 `date` / `node_id` 坏输入校验与 `kind` / 空 body 校验（坏输入未纳入演示） |
| `RegistryCenter` metrics（`aggregate_metrics_text` / `relabel`） | `MetricsHandle`、`CBackendServerManager.aggregate_metrics_text`、`relabel_prometheus_text` | 真实只遍历 `METRICS_SERVER_TYPES=("backtest", "proxy")`（不含 cms / cms_syncer / 其他分支 actuator_cms / t0_ics / test_condition），并发抓取（5s 超时）、HELP/TYPE 去重、为每个目标合成 `up`；Prometheus 侧需 `honor_labels: true`<br>demo 串行抓取（1.5s 超时）；每个节点只暴露一个指标（bes 为 `bepdemo_bes_served_total`，gateway 为 `bepdemo_proxy_requests_total`）；未跑 Prometheus |
| `BackendNode`（backtest） | `core/server/service.py`：`CQuantServer`、`QuoteStatusHandler`、`QuoteReloadHandler`、`QuoteUpdateDailyHandler`、`PushParquetHandler`、`CUpdateWorkerComponent` | 真实有 C++ 引擎线程池、行情 / 行业 / 板块加载、排队满 25s 且出队时判定过期（返回 HTTP 200 + Task timeout）等<br>demo 同步返回 `served_by`；`update_daily` / `reload` 直接写入固定 `TRADE_DATE` 便于校验（真实 `update_daily` 不接收日期，按交易日历推进）；`/api/quote/reload` 记录 `last_reload_date` |
| `BackendNode`（cache_update） | `core/server/cache_update_service/__init__.py`、`bin/cache_mgr_service.py` 的 `_report_reload_barrier` | demo 只模拟 `daily_all` 完成后的栅栏上报；真实 cms 还有任务调度、`UnifiedStatusHandler` 等；券商机房的 `cms_syncer` 也会注册并上报栅栏 |
| `start_heartbeat` | `quant.public/nquant/qbase/common/biz_util.py`：`CServerRegistExecuter` | 真实按 `heartbeat_interval`（默认 10s）注册；对域名先用 `gethostbyname_ex` 解析全部 IP，再用 `remote_ip` 拼 URL 逐 IP 注册（这就是 `tasks.be_center` 的用法）；demo 单 center 直接按 URL 注册 |
| 多实例拓扑 | `deploy/nginx/`、`deploy/quant-center/docker-compose/dc-quant_inputs_src.yml`、`deploy/quant-downstream/docker-compose/*.yml` | 真实是 Docker Swarm 多容器（`nginx`、`bep`、`be_center`、`bes` 等为 `mode: global`；券商还有 `cms_syncer`，总部有 `t0_ics` 等）；demo 用线程内 HTTP 服务 + 临时端口模拟，不涉及 Swarm DNS/VIP 与 `tasks.` 多 IP 解析 |

## 注意事项

- **线程模拟 vs 真实容器**：真实节点是 Docker Swarm 上的独立容器，网络为 overlay `be-network`；本 demo 在单进程内起多线程 HTTP 服务，停掉 `bes-2` 等价于容器退出且不优雅注销。demo 不模拟 Swarm DNS/VIP、`start-first` 滚动更新重叠窗口与实际摘除时延。
- **间隔与超时都调短了**：注册 / 续约 0.4s；center 健康检查阈值 1.0s、周期 0.25s、探活超时 0.5s（真实心跳 10s、健康检查 5s、探活 3s）；gateway 拉取周期 0.3s、单次超时 0.5s（真实 5s）；转发 0.8s（真实 30s）；`/api/status` 单节点 1.0s（真实 3s）；metrics 抓取 1.5s（真实 5s）；fanout / 广播默认 3s；entry 转发 10s。
- **node_id 是稳定身份，不是网络地址**：demo 的 `node_id` 形如 `bes.node-hq-1:8081`、`cms.node-hq-1:8070`、`bep.node-hq-1:8080`，对应部署侧 `NODE_ID={{.Service.Name}}.{{.Node.Hostname}}` + `get_node_id(port)` 的拼接；实际监听端口是临时端口。`/metrics` 的 `instance` 取 `node_id`，所以容器换 IP / 换端口也不断 series。
- **入口拦截范围与安全注意**：仓库模板 `deploy/nginx/nginx.conf` 用 `location = /api/register_server` 精确返回 403，注册只应内网直连 be_center 端口；但测试 / 正式上游归档的 nginx 配置存在不含该 location 的漂移，现网配置需以实际为准（本次未做运行态核对）。真实 nginx 没有 `/health` location，`/health` 不经 nginx，健康探活直连各节点端口；demo 的 entry 对 `/health` 返回 404。真实控制面还有 HTTP Basic 鉴权（8 个精确路径 + `/api/logs/` 前缀），demo 省略了鉴权；真实通用转发路由 `/api/bes/*`、`/api/cache/*` 不在鉴权白名单内，属于安全整改点。
- **注册校验（demo 简化 vs 真实缺口）**：demo 的 `RegistryCenter` 注册处理省略了 `server_type` 白名单、端口范围、内网 IP、`server_protocol` 与 `node_id` 字符校验，仅做类型兜底（`node_id` 缺省回退 URL 字符串）；真实 `RegisterServerHandler` 已有 `server_type` 白名单、`server_port` 必填、`server_host` 内网 IP 校验，但 `server_protocol` 与 `server_port` 未做严格类型校验、`node_id` 未校验类型，`server_url` 直接拼接可被构造外域地址，属于真实安全缺口（详见 [00_design/](../00_design/)）。真实 `register_server` 允许 `node_id` 为空并回退 URL 的 IP；本 demo 用 URL 字符串兜底。
- **教学简化（gateway 与 center 路由）**：demo 的 gateway 只实现转发 / 聚合 / 广播 / reload 路由，未实现 be_center 的控制面路由（`/api/push_index`、`/config_center/reload_barrier`、`/api/register_server`、`/api/server/query_server_list` 等），因此场景 ⑥ 与 cms 栅栏上报由调用方直连 center；真实 bep 与 be_center 同源（同一份 `bin/be_proxy.py`），共享同一套路由表，经 nginx `/api` 也能落到控制面路由。demo 的 center 还省去了 `/health` 路由（只探测后端节点）。
- **教学简化（并发与参数）**：为压缩篇幅，`mini_system.py` 未加锁，依赖 GIL 与列表 / 字典快照拷贝；只在低并发教学场景下使用，不代表生产线程安全写法。gateway 省略 busy 限流、重试预算令牌桶与 `need_check_heartbeat` 早唤醒；`/api/status` 省略 `date` 透传与顶层 `stats`；`/api/bes/<path>` 省略子路径合法性校验；center 的 `push_index` 省略 kind / 空 body 校验；backend 的 `update_daily` / `reload` 使用固定 `TRADE_DATE`。
- **T0 推送路径**：真实由主 cms（无 `-siu`）下载后先 push 本机房 be_center 再落盘，`push_url` 只取 `config_centers[0]`，失败仅告警、无重试与回执；be_center 把字节原样扇出给全部 bes（10s 超时）；bes 入队即返回 `{"status":0}`，由 `CUpdateWorkerComponent` 异步应用（单槽 freshest-wins + `updated_at` 时间闸门）。真实链路还有可靠性边界：`_download_index` 内部吞掉下载异常，`_poll_one` 随后仍把 `_local_updated_at` 推进到服务端版本，服务端版本不变时不会重试；push 失败时依赖 bes 本地磁盘扫盘兜底。demo 由 `run_demo.py` 直接对 center 发 `push_index`，bes 侧同步记录 `last_push`。
- **reload 栅栏边界**：demo 只有单个 center，栅栏状态保存在该进程内存；真实 `be_center` 多实例时每个进程各自维护状态，必须用 `-c http://tasks.be_center:8060` 让 cms 逐 IP 上报，否则各实例视图残缺、永不集齐；多实例集齐后又会各自扇出一次 `update_daily`。04:00 兜底全量 reload 由 config_center mode 的 `CDailyReloadTaskScheduler` 无条件执行，demo 未模拟该定时器（演示见 [04_control_plane/](../04_control_plane/)）。真实 `CReloadBarrier` 对 `date` 无格式校验、`node_id` 未校验类型；demo 同样省略坏输入校验。
- **快速失败、504 重试与 `need_check_heartbeat`**：真实 `CBackendServer.proxy_request` 中，连接失败与 Tornado `request_timeout` 超时都无 response、`e.code == 599` → 504 并置 `need_check_heartbeat`；外层 `asyncio.wait_for`（`request_timeout + 3s`）超时抛 `asyncio.TimeoutError` → 504 但不置位；其它异常 → 502。demo 对连接失败与超时统一映射 504（`result.error` 以 `connect` 或 `timeout` 开头），其它异常映射 502，只对 504 换节点重试并排除已试节点；省略 `need_check_heartbeat` 早唤醒与重试预算。8 个场景中节点掉线先被健康检查摘除，转发路径未触发 504 重试；重试预算的专门演示见 [03_gateway/](../03_gateway/)。
- **未在本机实测的内容**：Swarm 运行时的 `tasks.` 多 IP、VIP 随机路由、滚动更新重叠窗口、实际摘除时延与 Prometheus 抓取行为均未验证，只做静态代码与配置核对；真实 nginx 配置文件运行时行为未核对；504 换节点重试分支未在 05 全系统 8 场景中触发，也未单独构造挂起节点实测。本 demo 实测范围是上述线程版 mini 系统的 8 个场景、16 项检查与 3 个路由补测（见下）。
- **额外路由补测（不在 8 场景与 16 项检查内）**：用一次性脚本实际调用过 `POST entry/api/quote/reload`（3 台 bes 的 `last_reload_date` 均更新为 `2026-12-21`，HTTP 200）、`POST entry/api/quant/backtest_param/list`（转发到 bes，HTTP 200）与 `PUT entry/api/status`（HTTP 405）。

## 实际运行输出摘要

运行环境：2026-12-23，`/d/ProgramData/anaconda3/envs/quant311/python.exe`（Python 3.11.18）。实测退出码 0，16 项检查全部通过；连续运行 5 次均退出码 0、无 Traceback，demo 统计总耗时依次为 4.75s / 4.75s / 5.62s / 4.75s / 4.80s（进程墙钟 4.83–5.73s）；`--help` 正常打印参数说明后退出；清理后检查 8 个临时端口均不再监听、无残留非主线程。以下为其中一次运行的关键输出（端口每次随机）：

```text
启动完成（约 0.06s）：entry=http://127.0.0.1:56446
  gateway=http://127.0.0.1:56443  center=http://127.0.0.1:56433  注册表={'backtest': 3, 'cache_update': 2, 'proxy': 1}

① 入口转发与注册 403：entry 静态分流 → gateway 轮询 3 台 bes
  [通过] 6 次回测 served_by=['bes.node-hq-1:8081', 'bes.node-hq-2:8081', 'bes.node-hq-3:8081', 'bes.node-hq-1:8081', 'bes.node-hq-2:8081', 'bes.node-hq-3:8081']，轮询覆盖 3 台 bes 各 2 次
  [通过] GET /health → 404；POST /api/register_server → 403

② 状态聚合：GET /api/status + GET /api/bes/status/quote
  [通过] 聚合 5 个节点={'backtest': 3, 'cache_update': 2}（不含 bep），node_id 稳定
  [通过] 广播 /api/bes/status/quote → 3 台 bes，date=['2026-12-18', '2026-12-18', '2026-12-18']

③ metrics 聚合：GET /metrics → center 抓取 backtest + proxy
  up{instance="bes.node-hq-1:8081",server_type="backtest"} 1
  up{instance="bes.node-hq-2:8081",server_type="backtest"} 1
  up{instance="bes.node-hq-3:8081",server_type="backtest"} 1
  up{instance="bep.node-hq-1:8080",server_type="proxy"} 1
  样本示例：bepdemo_bes_served_total{instance="bes.node-hq-1:8081",server_type="backtest"} 2
  [通过] up 覆盖 3 台 bes + 1 台 bep 且全部可达
  [通过] metric=['bepdemo_bes_served_total', 'bepdemo_proxy_requests_total', 'up']；HELP/TYPE 去重、样本注入标签、cms 不纳入

④ 节点掉线故障转移：停 bes-2 → 心跳超时 + 健康检查摘除 → gateway 刷新
  [通过] 1.72s 内 bes-2 从 center 与 gateway 摘除
  [通过] 停后 6 次请求只落剩余 2 台 bes：['bes.node-hq-1:8081', 'bes.node-hq-3:8081', 'bes.node-hq-1:8081', 'bes.node-hq-3:8081', 'bes.node-hq-1:8081', 'bes.node-hq-3:8081']
  [通过] /api/status 聚合 4 个节点，不再包含 bes-2

⑤ 夜间 reload 栅栏：2 台 cms 都上报后，center 才通知存活 bes update_daily
  [通过] cms-1 上报：triggered=False pending=['cms.node-hq-2:8070']
  [通过] cms-2 上报：triggered=True pending=[]
  bes.node-hq-1:8081: last_update=2026-12-21 quote_max=2026-12-21 count=1
  bes.node-hq-3:8081: last_update=2026-12-21 quote_max=2026-12-21 count=1
  [通过] 存活 bes 日期推进到新交易日，已下线 bes-2 未被改写
  [通过] 重复上报 triggered=False，不重复扇出

⑥ T0 推送索引扇出：POST center /api/push_index → 全部存活 bes
  last_push=[{'kind': 'index', 'date': '20261221', 'bytes': 25, 'updated_at': '2026-12-21 17:00:00'}, {'kind': 'index', 'date': '20261221', 'bytes': 25, 'updated_at': '2026-12-21 17:00:00'}]
  [通过] 扇出 2 台存活 bes，kind/date/X-Updated-At/25 字节齐全

⑦ 新节点上线：启动 bes-4 → 注册 → gateway 发现 → 参与轮询
  [通过] 0.27s 内被发现并参与轮询：served_by=['bes.node-hq-1:8081', 'bes.node-hq-3:8081', 'bes.node-hq-4:8081', 'bes.node-hq-1:8081']，注册表={'backtest': 3, 'cache_update': 2, 'proxy': 1}

⑧ 注册中心不在热路径：停 center 后 gateway 用 last-good 继续转发
  [通过] 拉取失败 2 次仍保留 3 台并转发成功；新注册 status=None
  注意：demo 在拉取失败时保留 last-good；真实代码会清空列表并返回 503。

[清理] 已停止 entry / gateway / bes / cms / center。
全部场景完成：总耗时 5.17s；校验 16 项，通过 16 项，失败 0 项
```

`--help` 输出：

```text
usage: run_demo.py [-h]

05 全系统 mini 版：8 个场景一条命令跑通

options:
  -h, --help  show this help message and exit
```

## 相关链接（按学习顺序）

- [模块总览](../README.md)：由浅入深的学习路径、结论速览与术语表
- [上一阶段 04_control_plane/](../04_control_plane/README.md)：reload 栅栏、04:00 兜底、状态与 metrics 聚合
- [下一阶段 06_decision/](../06_decision/README.md)：决策辅助脚本与场景自测
- [00_design/](../00_design/)：复盘用——架构拆解与需求映射、决策指南
- 前序回顾：[02_registry/](../02_registry/)、[03_gateway/](../03_gateway/)、[04_control_plane/](../04_control_plane/)
