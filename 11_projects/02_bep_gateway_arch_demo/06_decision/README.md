# 06 决策工具：什么时候需要 bep？

> 阶段 6（L4 决策）：把 01–05 学到的机制变成可复用的判断尺子；也可跳过 demo 先跑 `--list` 看 10 个场景，再回头按需补课。学完后去 [00_design/](../00_design/README.md) 复盘代码证据与避坑清单。

## 用途

把 01–05 学到的机制（注册中心、业务感知网关、控制面）变成一把可复用的决策尺子：给定服务的部署形态与需求维度，按固定规则回答 **要不要自研 bep / be_center，以及为什么**。

- **给新项目用**：立项或架构评审时逐项勾选维度，判断 nginx + gunicorn/uvicorn 是否已经够用，什么时候才需要引入注册中心、业务感知网关或控制面。
- **给 quant.core.frame 复盘用**：10 个场景中的第 8 个就是它的现状，可以对照前面 01–05 的 demo，看每一分复杂度对应哪条需求。
- **给团队对齐用**：把“用了 Flask/Tornado 所以要写网关”“流量大所以要写网关”这类模糊理由，换成可逐项核对的维度。

判定只依赖部署形态与需求维度，与 Web 框架无关：Flask、FastAPI、Tornado 在同等规模、同等需求下结论相同。规则是经验阈值，不是硬性标准。

## 内容

| 文件 | 说明 |
|---|---|
| [01_decision_helper.py](01_decision_helper.py) | 决策助手：`SCENARIOS` 内置 10 个场景，`evaluate()` 实现判定规则，命令行支持 `--list`、`--scenario` 与默认全跑 |
| [README.md](README.md) | 本文件：用途、运行方式、输出字段解释、场景速查表、自测方法、真实项目映射与注意事项 |

脚本只依赖 Python 标准库，不依赖其他文件；不启动服务、不占端口、不发网络请求。

### 判定输出字段

`evaluate(scenario)` 返回一个 dict，字段分三组。

**输入与需求维度判定**

| 字段 | 计算规则 | 含义 |
|---|---|---|
| `name` | 取自场景定义 | 场景名 |
| `scale` | 取自场景定义 | 部署规模，取值：<br>`single_process`<br>`single_host_multi_worker`<br>`multi_host_static`<br>`multi_host_dynamic`<br>`multi_datacenter` |
| `needs_gateway` | `heterogeneous_roles or business_aware_balancing or custom_retry or scale == "multi_datacenter"` | 是否需要应用层网关 |
| `needs_registry` | `dynamic_membership` | 是否需要服务发现（平台已覆盖时看 `registry_self_built`） |
| `needs_control_plane` | `coordination or aggregation` | 是否需要控制面（跨实例协调或统一聚合） |
| `needs_standard_lb` | `scale in ("multi_host_static", "multi_host_dynamic", "multi_datacenter")` | 入口是否需要标准负载均衡 |

**自研判定**

| 字段 | 计算规则 | 含义 |
|---|---|---|
| `registry_self_built` | `dynamic_membership and not platform_discovery` | 是否需要自研注册中心 |
| `gateway_self_built` | `needs_gateway and not platform_gateway` | 是否需要自研网关 |
| `registry_mode` | 按 `dynamic_membership` 与 `platform_discovery` 取值 | 服务发现文字结论：<br>`成员静态，不需要服务发现`<br>`平台已覆盖，不需要自研`<br>`无平台覆盖，需要引入或自研` |

**结论与解释**

| 字段 | 说明 |
|---|---|
| `verdict` | 最终判定字符串，取值见下方规则表 |
| `recommended` | 1–4 条可执行建议，含工具、命令或模式<br>外部命令为示例，未在本机实测 |
| `why` | 2–4 条原因，逐条引用命中的维度字段名 |

`verdict` 按以下优先级产生（与 `evaluate()` 代码一致）：

| 优先级 | 条件 | verdict |
|---|---|---|
| 1 | `scale == "single_process"` | `不需要` |
| 2 | `scale == "single_host_multi_worker"` 且无高级需求 | `不需要` |
| 3 | `needs_registry` 或 `needs_gateway` 为真，且 `registry_self_built` 或 `gateway_self_built` 为真 | `需要自研轻量网关/注册中心`（若 `needs_control_plane` 为真，追加 ` + 控制面`） |
| 4 | `needs_registry` 或 `needs_gateway` 为真，自研为假，且 `needs_control_plane` 为真 | `用现成网关/服务发现，控制面另做` |
| 5 | `needs_registry` 或 `needs_gateway` 为真，自研为假，且无控制面需求 | `不需要自研，用现成基础设施` |
| 6 | 只有 `needs_control_plane` 为真 | `需要控制面（不一定要网关）` |
| 7 | 其余情况（含 `multi_host_static`，静态成员） | `不需要` |

“高级需求”指 `needs_gateway`、`needs_registry`、`needs_control_plane` 任一为真；`tls_static_auth` 作为入口通用能力单独处理，不计入高级需求。

优先级与规则编号对应：1 = 规则 1、2 = 规则 2、3 = 规则 3a/3b、4 = 规则 3c、5 = 规则 3d、6 = 规则 4、7 = 规则 5（规则编号见 [决策指南 §2.3](../00_design/20261221_02_需要bep吗_决策指南.md)）。内置 10 个场景覆盖规则 1、2、3a、3d、4、5；规则 3b（只自研、无控制面）、3c（用现成网关/服务发现，控制面另做）与 `platform_gateway=True` 改变结论的情形未被内置场景覆盖，可手工构造场景 dict 调用 `evaluate()`。

### 10 个场景速查表

| # | 场景 | 判定 | 推荐要点 |
|---|---|---|---|
| 1 | 本地开发：单个 Flask 服务 | 不需要 | 单进程直接运行：Flask `flask run`<br>FastAPI `uvicorn app:app` |
| 2 | 单机生产：FastAPI 4 worker | 不需要 | 同机多 worker：`gunicorn -w 4` / `uvicorn --workers 4`<br>多 worker 共享监听端口 |
| 3 | 多机静态部署：Flask + nginx upstream | 不需要 | 多实例静态入口：nginx `upstream` / 云 LB / K8s Service<br>节点变更改配置并 reload |
| 4 | K8s 上多副本 FastAPI + Ingress | 不需要自研，用现成基础设施 | K8s EndpointSlice + readinessProbe + Ingress<br>不重复造注册中心/网关 |
| 5 | 普通业务 API：要 HTTPS/登录/限流 | 不需要 | 交给 nginx / API 网关 / 框架中间件<br>HTTPS、静态文件、登录鉴权、普通限流 |
| 6 | 多实例夜间统一刷新 + 聚合加载状态 | 需要控制面（不一定要网关） | 入口用 nginx `upstream` / 云 LB / K8s Service<br>控制面（可独立小服务）：栅栏触发或全节点推送 + `/api/status`、`/metrics` 聚合<br>可用 MQ/发布订阅、共享 ready marker、工作流（Airflow/Argo）、Prometheus + Grafana |
| 7 | 多机房 + 异构节点 + 业务负载 + 协调 | 需要自研轻量网关/注册中心 + 控制面 | 假设场景：GSLB/DNS/云 LB 做多机房入口<br>注册中心优先 Consul/Nacos，网关先评估 Envoy/Kong/APISIX/OpenResty，业务语义强再自研<br>控制面可独立小服务，或用 MQ/Airflow |
| 8 | quant.core.frame 现状 | 需要自研轻量网关/注册中心 + 控制面 | 已自建，评估维持/收敛<br>GSLB、Consul/Nacos、MQ/发布订阅、Prometheus + Grafana 等可替代通用部分 |
| 9 | 单机 4 实例 + 滚动重启 + 健康检查 | 不需要 | 多实例静态入口：nginx `upstream` / 云 LB / K8s Service<br>优雅下线/就绪摘除 + nginx OSS 仅被动健康检查（max_fails）<br>主动探活用云 LB/Envoy/K8s；POST 非幂等慎自动重试 |
| 10 | 秒级把当日行情推给所有计算节点 | 需要控制面（不一定要网关） | 入口用 nginx `upstream` / 云 LB / K8s Service<br>控制面做栅栏统一触发/广播，或用 MQ/发布订阅、共享存储 ready marker、工作流（Airflow/Argo） |

完整的五问决策树、维度打勾、各场景的推荐与原因、自测题，见 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md)；quant.core.frame 的组件、链路与需求映射见 [架构拆解与需求映射](../00_design/20261221_01_架构拆解与需求映射.md)。本表的场景名与判定与脚本 `SCENARIOS` 及运行输出逐项一致，推荐要点为摘要，完整建议与原因见运行输出。

## 常用操作

### 运行

在 `06_decision/` 目录下执行；`PY` 可换成任意 Python 3.11+ 可执行文件：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"   # 或任意 Python 3.11+ 可执行文件

# 默认：评估全部 10 个场景，随后输出决策速查表与结论回顾
"$PY" 01_decision_helper.py

# 列出内置场景编号、名称与 scale
"$PY" 01_decision_helper.py --list

# 只评估一个场景：编号、完整中文名或唯一子串
"$PY" 01_decision_helper.py --scenario 3
"$PY" 01_decision_helper.py --scenario "quant.core.frame 现状"

# 查看帮助
"$PY" 01_decision_helper.py --help
```

输出分三段：`① 逐场景评估`（场景标题、关键维度、note、判定、推荐、原因）、`② 决策速查表`（`# | 场景 | 判定 | 关键原因`）、`③ 结论回顾`（三句结论）；输出为纯文本多行，不做终端宽度对齐与边框。`--scenario` 只输出 `① 单场景评估` 的一个场景详情；`--scenario` 与 `--list` 互斥，编号越界、子串命中多个场景或查不到场景时退出码为 2 并给出提示。默认全量、`--list` 与 `--scenario` 三种输出末尾都会附同一页脚：“注：gunicorn/uvicorn/nginx/K8s/Consul/Nacos/Envoy/MQ 等外部组件与配置为通用示例，未在本机实测。”

### 自测方法

1. **先自己判断**：不运行脚本，用 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md) 的五问决策树对 10 个场景逐个打勾，写下 `scale` 与 9 个布尔维度（动态成员、异构角色、业务负载、自定义重试、协调、聚合、平台发现、平台网关、TLS/静态/鉴权），再写出自己的判定。
2. **逐条对答案**：用 `--scenario N` 对照“关键维度”“判定”“推荐”“原因”；需要程序化核对时加载脚本调用 `evaluate(SCENARIOS[N-1])`，查看返回 dict 中的四个 `needs_*`、`registry_self_built`、`gateway_self_built` 与 `registry_mode`。
3. **看解释而不只记结论**：若判定与预期不一致，回看“推荐”和“原因”命中了哪些维度，再对照决策指南对应条目；十场景速查表只用于快速定位。
4. **迁移到自己的项目**：按同样维度给手头项目打勾，对照决策指南的“新 Flask/FastAPI 项目落地清单”判断所处规模与升级信号；也可以复制 `SCENARIOS` 中相近的一条字典，改字段后直接调用 `evaluate()`。

## 对应真实项目

脚本中的维度与判定都能在 quant.core.frame 找到对应的需求或实现；下表用符号定位证据（不写行号）。证据按分析基线 `quant.core.frame` 的 `dev_5.03` 分支（HEAD `1f6e0d02`，2026-12-16，2026-12-21 查阅）。分支差异：`master` / `dev` / `inst_rank` 的 `ALLOWED_SERVER_TYPES` 另含 `actuator_cms`（仅状态 / 日志；`master` / `dev` 另有 `/api/actuator*` 看板代理与 `/api/actuator/` 鉴权前缀），并含 bes 的 T0 路由 `/api/quant/backtest/t0`、`/api/quant/backtest_param/t0_signal_detail`，且 `ai_refs/` 为子目录结构；本模块以 `dev_5.03` 为准。除此以外核心机制一致。

| 决策维度 | quant.core.frame 证据 |
|---|---|
| 动态成员<br>服务发现 | `bin/be_proxy.py` 用 `-c` 区分 bep 与 be_center<br>`CServerRegistExecuter`（`quant.public/nquant/qbase/common/biz_util.py`）按心跳向 `tasks.be_center` 解析出的每个 IP 注册<br>`CBackendServerManager.register_server` / `_update_servers_from_config_centers` / `_health_check_servers`（`core/server/proxy.py`）维护注册表并探活摘除 |
| 异构角色路由 | `ALLOWED_SERVER_TYPES = ("backtest", "cache_update", "proxy")`（基线 `dev_5.03`；`master` / `dev` / `inst_rank` 分支自 65e2baf8 起另含 `actuator_cms`，仅状态/日志，不进转发池与栅栏）<br>`backtest_servers` 转发池<br>`CacheForward`、`CacheRawForward`、`BesBroadcastProxy`（`core/server/proxy.py`） |
| 业务感知负载 | `CBackendServer.calc_req_count` / `request_load_capacity`<br>`get_next_backtest_server` 跳过 `calc_req_count >= request_load_capacity` 的 busy 节点，全忙返回 503<br>仅核心回测路由 `count_load=True` |
| 自定义重试与预算 | `BacktestForwardProxy._do_forward` 只对 `status_code == 504` 换节点重试，`max_attempts = max(1, min(max_retries, backtest_server_count))`<br>`try_consume_retry_budget` / `refill_retry_budget`（上限 100，每次拿到后端响应回填 0.1）<br>`CBackendServer.proxy_request` 负责 504/502 映射 |
| 跨实例协调 | `CBackendServerManager.report_reload_done`（由 `CReloadBarrier.post` 调用，`core/server/proxy.py`）等全部存活 `cache_update` 上报后触发统一下发 `update_daily`<br>`CDailyReloadTaskScheduler` 在 04:00 无条件兜底全量 reload<br>`PushIndexHandler` 向全部 bes 扇出 `/api/push/parquet` |
| 统一视角<br>聚合 | `BackendStatusProxy`（`/api/status`，遍历本地 `server_map`，含 `backtest` 与 `cache_update` 等非 proxy 类型；不含 bep、be_center、t0_ics、test_condition）<br>`MetricsHandle`（`/metrics` 聚合 `backtest` 与 `proxy`，注入 `instance=node_id`；不含 cms、cms_syncer、t0_ics、test_condition）<br>`BesBroadcastProxy` 与日志门面 |
| 稳定身份 | `get_node_id`（`quant.public/nquant/qbase/common/util.py`）：`NODE_ID` 环境变量或 hostname，拼端口<br>部署侧 `NODE_ID={{.Service.Name}}.{{.Node.Hostname}}` |
| 已由 nginx 承担的静态分流 | `deploy/nginx/nginx.conf` 直连分流：<br>`/api/read_from_cache`、`/api/cache/raw/` → `cms:8070`<br>`/api/t0_index_calc` → `t0_ics:8072`<br>`/config_center`、`/metrics` → `be_center:8060`<br>`/api/register_server` → 直接 403 |

两个与决策直接相关的现状补充：

- `t0_ics` 不向 be_center 注册，不在 `/api/status` 与 `/metrics` 聚合范围，也不参与 reload/update_daily/push 扇出；它靠 nginx 固定路径直连与“下载/拉取”链工作，是“并非所有服务都要挂进网关/注册中心”的反例。
- be_center 不在请求热路径：单次请求不查询 be_center，bep 约每 5s 拉取一次列表。当前实现（`CBackendServerManager._update_servers_from_config_centers`）在全部 center 不可达、HTTP 非 200、`status != 0` 或返回空列表（无有效结果）时，会清空本地后端列表；下一轮拉取失败后返回 503 `No available backend servers`（连接被拒很快；请求超时则最多再加 5s）。教学 demo 保留 last-good 是标注过的改进；若要学“注册中心故障不影响存量转发”，应把这里当作真实缺陷案例，而不是把弹性当作现状。详见 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md) 的避坑清单与事实校正。

## 注意事项

- **规则是经验阈值，不是硬性标准**：10 个场景用于示范判断方法；真实项目可能只命中部分维度，应按“注册中心 / 通用转发 / 业务感知网关 / 控制面 / 监控聚合”逐项拆开看，避免全有或全无。
- **平台已覆盖时不要重复造**：已有 K8s Service/EndpointSlice、Ingress、Consul/Nacos、云 LB 或 API 网关/Service Mesh 时，先评估现成组件能否满足；只有业务语义（在途容量、重试预算、栅栏）无现成解或环境不允许引入时，才考虑自研。脚本的 `platform_discovery` / `platform_gateway` 两个字段就是为这一层准备的。
- **框架不是判定输入**：脚本没有框架字段；Flask、FastAPI、Tornado 在同等规模与需求下判定相同。多 worker 做的是进程并发，不是多节点治理。
- **TLS/静态/登录/普通限流不是 bep 的理由**：它们交给 nginx、API 网关或框架中间件；只有“按业务在途负载/容量准入、异构角色路由、504 换节点重试预算”才需要业务感知网关。
- **多机房不等于自研网关**：跨机房请求入口靠 GSLB/DNS/云 LB，跨机房数据靠同步、拉取、对象存储或 CDN；只有叠加业务语义入口治理与跨实例协调时，自研才成立。
- **场景 7 与 8 判定相同但口吻不同**：7 是假设场景，用来演示维度如何组合；8 是 quant.core.frame 现状，属于“已经自建”，评估重点是维持与收敛，而不是论证继续扩张。
- **场景 9 的“健康检查”**：nginx 开源版提供被动健康检查（`max_fails` / `fail_timeout`），配合优雅下线、就绪摘除与合理的滚动发布通常足够；需要主动探测或更细粒度摘除时，再评估 Envoy、云 LB 等。POST 非幂等请求不宜依赖自动重试。相关配置为示例，未在本机实测。
- **场景 9 的 scale 归类**：单机 4 实例（多端口）与多机静态实例成员都固定，规则共用 `multi_host_static` 近似归类；helper 的推荐写“多实例静态入口”，原因写“多实例静态清单（单机多端口或多机）”，节点变更改配置并 reload 见场景 3 的 note。
- **统一鉴权要配路由白名单**：quant.core.frame 的 Basic 鉴权只覆盖 `AUTH_EXACT_PATHS` 与 `/api/logs/` 前缀，通用 `/api/bes/*`、`/api/cache/*` 转发路由不在白名单内，可绕到控制路径；如果以“集中鉴权”作为自研网关理由，设计时必须限制子路径与方法，避免自造旁路。
- **规则一致性**：脚本的 `SCENARIOS`、`evaluate()` 与 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md) 的 10 场景总表共用同一口径；调整判定时需两边同步，并重跑 `--scenario` 核对。
- **未实测声明**：本目录实际可运行的是 `01_decision_helper.py`（纯标准库）。文中出现的 gunicorn、uvicorn、flask、nginx、K8s Ingress、Consul、Nacos、Envoy、MQ、Airflow、Prometheus、Grafana 等外部组件与配置均为通用示例，未在本机实测（quant311 内无这些 Web 框架/服务器/中间件）；helper 每次运行（含 `--list`、`--scenario`）末尾也会打印同一提示。

## 相关链接（按学习顺序）

- [模块总览](../README.md)
- [上一阶段 05_full_system/](../05_full_system/README.md)：mini 全系统串联
- [复盘：00_design 目录](../00_design/README.md)
- [00_design：需要 bep 吗决策指南](../00_design/20261221_02_需要bep吗_决策指南.md)
- [00_design：架构拆解与需求映射](../00_design/20261221_01_架构拆解与需求映射.md)
- 前序阶段：[01_no_bep](../01_no_bep/README.md)、[02_registry](../02_registry/README.md)、[03_gateway](../03_gateway/README.md)、[04_control_plane](../04_control_plane/README.md)、[05_full_system](../05_full_system/README.md)
