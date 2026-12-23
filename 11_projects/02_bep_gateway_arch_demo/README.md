# bep 网关架构学习 Demo —— 什么时候需要自己写网关？

> 从真实项目 `quant.core.frame` 的部署与代码出发，把 `nginx → bep → bes` 这一层拆成 6 个可运行阶段：先看没有 bep 的常规服务如何部署，再逐步加上注册中心、业务感知网关、控制面，最后用决策工具回答「什么情况下需要 bep、什么情况下不需要」。

- **bep** = backend proxy，业务代理网关。`bep` 与 `be_center` **同源**（同一份 `bin/be_proxy.py`），但部署为独立服务 / 进程 / 端口：bep 8080 带 `-c` 启动（gateway mode），be_center 8060 不带 `-c` 启动（config_center mode）。
- **一句话定位**：Flask、FastAPI、Tornado 不会因为用了框架就需要 bep；需要它的是**多节点部署与运维需求**——节点动态上下线、异构角色共享入口、按在途业务负载分流、跨节点协调（夜间 reload 栅栏）与统一状态 / 指标聚合。大多数单实例或单机多 worker 服务用不到这一层。
- **同系列**：与 [01_ntrade_arch_demo](../01_ntrade_arch_demo/) 同属「项目实战」：从真实项目提炼可运行的微缩 demo，每个 demo 只用 Python 标准库。
- **分析对象**：`quant.core.frame` 的 `dev_5.03` 分支（HEAD `1f6e0d02`，2026-12-16，2026-12-21 查阅；只读核对代码与部署配置，未做运行态实测）。分支差异：`master` / `dev` / `inst_rank` 的 `ALLOWED_SERVER_TYPES` 另含 `actuator_cms`（仅状态 / 日志；`master` / `dev` 另有 `/api/actuator*` 看板代理与 `/api/actuator/` 鉴权前缀），并含 bes 的 T0 路由 `/api/quant/backtest/t0`、`/api/quant/backtest_param/t0_signal_detail`，且 `ai_refs/` 为子目录结构；本模块以 `dev_5.03` 为准。除这些差异外，bep / be_center / bes 的核心机制一致。事实出入与文档漂移以代码为准，汇总在 [00_design/](00_design/README.md)。

> **白话版（先记个印象）**：nginx 是门卫，bep 是调度台，be_center 是花名册，bes 是真正干活的算力节点，cms 是夜里备数据的人。小服务只需要一个干活的（或几个 worker）；节点多了、会上下线、要按业务负载调度、还要统一刷新和汇总状态时，才需要调度台和花名册。

## 先看结论

| 场景 | 推荐架构 | 需要自研 bep？ | 规则判定（helper 输出） |
|---|---|---|---|
| 本地开发：单个 Flask 服务 | `flask run`<br>`python app.py`<br>`uvicorn app:app` | 不需要 | `不需要` |
| 单机生产：FastAPI 4 worker | `gunicorn -w 4 ...`<br>`uvicorn --workers 4`<br>可选：nginx 做 TLS / 静态 | 不需要 | `不需要` |
| 多机静态部署：Flask + nginx upstream | nginx `upstream`<br>云 LB<br>K8s Service | 不需要 | `不需要` |
| K8s 上多副本 FastAPI + Ingress | Service + EndpointSlice + Ingress<br>平台服务发现 | 不需要自研，用现成基础设施 | `不需要自研，用现成基础设施` |
| 普通业务 API：要 HTTPS/登录/限流 | nginx<br>API 网关<br>框架中间件 | 不需要 | `不需要` |
| 多实例夜间统一刷新 + 聚合加载状态 | 控制面（独立小服务 / 运维平台 / 调度器 + 共享 ready marker）<br>入口仍用 nginx upstream / 云 LB | 不需要业务代理网关<br>需要控制面 | `需要控制面（不一定要网关）` |
| 多机房 + 异构节点 + 业务负载 + 协调 | GSLB / DNS / 云 LB 就近接入<br>业务感知网关（先评估现成 API 网关，业务语义强再自研）<br>服务发现 + 控制面 | 需要自研轻量网关 / 注册中心 + 控制面（或现成组件组合） | `需要自研轻量网关/注册中心 + 控制面` |
| quant.core.frame 现状 | nginx + bep + be_center + bes + cms<br>已建成时评估维持 / 收敛 | 需要自研轻量网关 / 注册中心 + 控制面 | `需要自研轻量网关/注册中心 + 控制面` |
| 单机 4 实例 + 滚动重启 + 健康检查 | nginx upstream 或云 LB<br>优雅下线 + 就绪摘除<br>按需主动探活 | 不需要 | `不需要` |
| 秒级把当日行情推给所有计算节点 | 控制面扇出<br>MQ 发布订阅<br>共享存储 ready marker | 不需要业务代理网关<br>需要控制面或消息广播 | `需要控制面（不一定要网关）` |

> 上表 10 行与 [决策指南](00_design/20261221_02_需要bep吗_决策指南.md) §1.2 的 10 个内置场景一一对应；场景名与“规则判定”列与 [06_decision/](06_decision/README.md) 判定工具的输出逐字一致，推荐架构与“需要自研 bep？”为可执行建议。核心口径：**标准设施能替代的部分（通用路由、TLS、服务发现、监控、消息广播）优先用现成组件；动态成员没有平台覆盖、按业务语义的在途负载、跨节点协调等现成组件不直接提供的部分，才需要自研**，不必「全有或全无」。内置 10 个场景覆盖规则 1、2、3a、3d、4、5；规则 3b（只自研、无控制面）、3c（用现成网关/服务发现，控制面另做）与 `platform_gateway=True` 改变结论的情形未被内置场景覆盖，可手工构造场景 dict 调用 `evaluate()`。详见 06_decision README 与指南 §2.3。

> **第一次学就直接从这里开始**：只看本页「先看结论」+ 下文「术语表」，然后打开 [01_no_bep/README.md](01_no_bep/README.md) 跑第一个 demo；`00_design` 先不用打开 —— 它是学完 01–06 后的复盘答案与代码证据。

## 三句要点

1. **不是框架需要**：bep 不属于 Flask、FastAPI、Tornado 的任何框架特性；单实例，以及无任何高级需求（无动态成员、无业务语义入口治理、无跨实例协调 / 聚合）的单机多 worker 不需要它，多机静态入口用 nginx upstream 或云 LB 即可；有任意高级需求（如每个 worker 各自缓存需统一刷新、按在途业务负载治理等）时按控制面 / 网关评估，不一定要网关。
2. **是部署与运维需求**：`quant.core.frame` 的 bep 来自多节点动态上下线、异构角色共享入口、按在途业务负载分流与过载保护、504 换节点重试与重试预算、夜间 reload 栅栏与状态 / 指标聚合等需求；需求清单决定要不要这一层，而不是框架选型。
3. **按需求拆开评估**：把「注册中心 / 通用转发 / 业务感知网关 / 控制面 / 监控聚合」分开看；通用部分优先用现成组件（nginx、K8s、Consul / Nacos、云 LB、Prometheus、MQ、工作流调度），业务专属部分再考虑自研轻量组件，不必全盘照搬 `quant.core.frame`。

## 怎么学（由浅入深）

| 层次 | 学什么 | 先做什么 | 学完能回答 |
|---|---|---|---|
| **L0 直觉** | 本页「先看结论」「术语表」 | 记住 bep / be_center / bes / cms 各是什么，先不打开长文档 | bep 跟 Flask 有关系吗？ |
| **L1 基线** | [01_no_bep/](01_no_bep/README.md) | 先跑 `01_single_process.py`，再跑 `02_static_upstream.py`，最后看 `03_multi_worker_notes.md` | 为什么大多数服务停在 gunicorn / uvicorn + nginx？ |
| **L2 机制** | [02_registry/](02_registry/README.md) → [03_gateway/](03_gateway/README.md) | 先跑 02 看「谁在线」，再跑 03 看「怎么选、怎么退、怎么不放大」 | 注册中心和业务感知网关各解决什么？ |
| **L3 系统** | [04_control_plane/](04_control_plane/README.md) → [05_full_system/](05_full_system/README.md) | 先跑 04 看栅栏与聚合，再跑 05 一条命令串起全链路 | 控制面为什么必要？全链路怎么协同？ |
| **L4 决策与深挖** | [06_decision/](06_decision/README.md) → [00_design/](00_design/README.md) | 先跑 helper 自测 10 场景，再读决策指南与架构拆解查证据、漂移、避坑 | 新项目怎么判？`quant.core.frame` 为什么这么做？ |

> **推荐顺序：01 → 02 → 03 → 04 → 05 → 06 → 00_design（复盘/查依据）**。目录编号沿用同系列约定，`00_design` 不是起步必读；先跑 demo 建立直觉，再读答案，比一上来啃两篇长文档更轻松。
> 每阶段只引入一个新概念：L1 没有网关也能跑 → L2 动态节点与网关 → L3 控制面与全系统 → L4 决策与真实项目深挖。
> 只想快速判断自己的项目：可直接看 [决策指南 §1–§2](00_design/20261221_02_需要bep吗_决策指南.md) 或跑 [06_decision](06_decision/README.md)；想先看最终答案：读 [架构拆解](00_design/20261221_01_架构拆解与需求映射.md)（较长，建议学完 demo 再精读）。

## 学习路线与真实项目映射（由浅入深）

| 层次 | 目录 | 主题 | 核心问题 | 对应真实项目（`quant.core.frame/` 下） |
|---|---|---|---|---|
| L1 | [01_no_bep/](01_no_bep/README.md) | 没有 bep 的常规部署：单进程 / 单机多 worker / 静态 upstream | 不做网关时服务怎么跑？多 worker 与多机的边界在哪？ | 对照组：通用 Flask / FastAPI + gunicorn / uvicorn + nginx upstream（通用示例，未在本机实测） |
| L2 | [02_registry/](02_registry/README.md) | 心跳注册、拉取列表、健康检查摘除 | 节点动态上下线时，网关怎么知道「谁还在」？ | `CServerRegistExecuter`（`quant.public/nquant/qbase/common/biz_util.py`）<br>`CBackendServerManager.register_server`<br>`CBackendServerManager._health_check_servers`<br>`CBackendServerManager._update_servers_from_config_centers`<br>`QueryServerListHandler`<br>后四项均在 `core/server/proxy.py` |
| L2 | [03_gateway/](03_gateway/README.md) | 按在途容量分流、busy 跳过、故障转移、504 重试与重试预算 | 为什么普通轮询不够？故障时怎么退、怎么不放大？ | `CBackendServerManager.get_next_backtest_server`<br>`BacktestForwardProxy._do_forward`<br>`BacktestForwardProxyNoMetrics`<br>`CBackendServer.proxy_request`<br>`CWebProxyApp.create_app`（以上均在 `core/server/proxy.py`） |
| L3 | [04_control_plane/](04_control_plane/README.md) | reload 栅栏、04:00 兜底 reload、状态广播、`/metrics` 聚合与稳定 `node_id` | 怎么等所有节点就绪后统一刷新？多实例的坑在哪？ | `CReloadBarrier`<br>`CDailyReloadTaskScheduler`<br>`BackendStatusProxy`<br>`BesBroadcastProxy`<br>`CBackendServerManager.aggregate_metrics_text`<br>以上均在 `core/server/proxy.py`<br>`get_node_id`（`quant.public/nquant/qbase/common/util.py`）<br>`_report_reload_barrier`（`bin/cache_mgr_service.py`） |
| L3 | [05_full_system/](05_full_system/README.md) | 全系统串联：entry（nginx）→ gateway（bep）→ registry（be_center）→ bes + cms | 所有概念合在一起怎么跑？转发、状态、掉线、栅栏、推送、上线、停 center、metrics 如何协同？ | `deploy/nginx/nginx.conf`<br>`deploy/` 下 compose<br>`PushIndexHandler`<br>`push_index_to_backtest_servers`<br>`PushParquetHandler`（`core/server/service.py`）<br>2~4 阶段涉及的全部 symbol |
| L4 | [06_decision/](06_decision/README.md) | 决策工具：10 个场景的规则化判定与自测 | 拿到一个新项目，怎么判断需不需要自研？ | 从 `quant.core.frame` 反推的需求清单 + 标准替代方案（nginx / K8s / Consul / Nacos / 云 LB / Prometheus / MQ 等；通用示例，未在本机实测） |
| L4 复盘 | [00_design/](00_design/README.md) | 决策指南 + 架构拆解与需求映射（答案与地图） | 系统全貌是什么？每条需求的代码证据在哪？文档与代码有哪些出入？ | `bin/be_proxy.py`<br>`core/server/proxy.py`<br>`bin/be_service.py`<br>`bin/cache_mgr_service.py`<br>`bin/t0_ic_service.py`<br>`deploy/nginx/nginx.conf`<br>`deploy/` 下 compose 配置 |

> 表中文件路径均相对分析对象 `quant.core.frame/`；符号定位使用类名 / 方法名，不写行号（行号会随代码演进漂移）。`PushIndexHandler` 与 `push_index_to_backtest_servers` 位于 `core/server/proxy.py`。

## 目录结构

```
02_bep_gateway_arch_demo/
├── README.md                           # 本文件：定位、结论、由浅入深的学习路径、术语与导航
├── 01_no_bep/                          # L1 基线：常规部署，不需要 bep
│   ├── README.md
│   ├── 01_single_process.py            # 单进程 HTTP 服务（支持 --serve 前台常驻）
│   ├── 02_static_upstream.py           # 多进程 worker + 静态 upstream 模拟
│   └── 03_multi_worker_notes.md        # gunicorn / uvicorn / nginx 速查（示例，未实测）
├── 02_registry/                        # L2 机制①：注册中心与心跳
│   ├── README.md
│   └── 01_heartbeat_registry.py        # 推注册 + 拉列表 + 健康检查摘除
├── 03_gateway/                         # L2 机制②：业务感知网关
│   ├── README.md
│   ├── 01_load_balance_busy_skip.py    # 按在途容量分流、busy 跳过、角色路由
│   └── 02_failover_retry_budget.py     # 504 换节点重试、重试预算、业务错误不重试
├── 04_control_plane/                   # L3 系统①：控制面与聚合
│   ├── README.md
│   ├── 01_reload_barrier.py            # reload 栅栏、多中心 VIP 坑、04:00 兜底
│   └── 02_broadcast_status_metrics.py  # 状态广播、/metrics 聚合、稳定 node_id
├── 05_full_system/                     # L3 系统②：mini 全系统（一条命令串起全部概念）
│   ├── README.md
│   ├── common.py                       # HTTP 服务 / 客户端 / 静音 Handler 基础设施
│   ├── mini_system.py                  # 四角色：BackendNode(bes/cms)、RegistryCenter(be_center)、Gateway(bep)、StaticEntry(nginx)
│   └── run_demo.py                     # 8 个场景的完整演示入口
├── 06_decision/                        # L4 决策：决策工具与自测
│   ├── README.md
│   └── 01_decision_helper.py           # 10 个内置场景的判定（--list / --scenario）
└── 00_design/                          # L4 复盘：答案与地图（学完 01–06 再读）
    ├── README.md
    ├── 20261221_01_架构拆解与需求映射.md
    └── 20261221_02_需要bep吗_决策指南.md
```

> 每个非空目录都有 `README.md`：先读目录 README 了解该阶段的用途与输出解读，再读代码。目录编号沿用同系列约定，**学习顺序按 01 → 06 → 00_design**。

## 运行方式

需要 **Python 3.11+**，所有 demo 只用标准库，**无需安装任何依赖**。本机使用 quant311（`/d/ProgramData/anaconda3/envs/quant311/python.exe`，Python 3.11.18）；换机器时把 `PY` 换成任意 Python 3.11+ 的 `python` 即可。以下命令以 Git Bash 为例，在仓库根目录 `pycookbook/` 下执行；PowerShell / cmd 下把 `PY` 换成 `D:\ProgramData\anaconda3\envs\quant311\python.exe`。阶段 5 的 `run_demo.py` 依赖同目录模块，上行命令用子 shell `cd` 进入目录执行（也可以先进入 `05_full_system/` 再运行 `"$PY" run_demo.py`）。

```bash
  # 以下命令在仓库根目录 pycookbook/ 下执行（Git Bash）
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"

  # 阶段 1：不需要 bep 的常规部署
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/01_single_process.py
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/02_static_upstream.py

  # 阶段 2：注册中心与心跳
"$PY" 11_projects/02_bep_gateway_arch_demo/02_registry/01_heartbeat_registry.py

  # 阶段 3：业务感知网关
"$PY" 11_projects/02_bep_gateway_arch_demo/03_gateway/01_load_balance_busy_skip.py
"$PY" 11_projects/02_bep_gateway_arch_demo/03_gateway/02_failover_retry_budget.py

  # 阶段 4：控制面与聚合
"$PY" 11_projects/02_bep_gateway_arch_demo/04_control_plane/01_reload_barrier.py
"$PY" 11_projects/02_bep_gateway_arch_demo/04_control_plane/02_broadcast_status_metrics.py

  # 阶段 5：多文件 mini 系统（推荐进入目录运行）
(cd 11_projects/02_bep_gateway_arch_demo/05_full_system && "$PY" run_demo.py)

  # 阶段 6：决策工具（默认评估全部 10 个场景；也可 --list / --scenario 中文名或编号）
"$PY" 11_projects/02_bep_gateway_arch_demo/06_decision/01_decision_helper.py
"$PY" 11_projects/02_bep_gateway_arch_demo/06_decision/01_decision_helper.py --list
"$PY" 11_projects/02_bep_gateway_arch_demo/06_decision/01_decision_helper.py --scenario 8
```

- 每个 demo 按 `① ② ③` 打印关键过程与结论，完成后自动退出（退出码 0）；只监听 `127.0.0.1` 临时端口，结束时在 `finally` 中清理线程 / 服务 / 子进程。
- 阶段 5 包含 8 个场景，需要等待注册、摘除与刷新，耗时比单文件 demo 长，全程无需人工输入；推荐进入 `05_full_system/` 目录运行（模块间按同目录导入）。
- 阶段 6 的 `--scenario` 支持中文场景名或编号；编号与场景名的对照可用 `--list` 查看（上例的 8 是 `quant.core.frame` 现状）。
- 需要前台体验单进程服务时，运行 `"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/01_single_process.py --serve`（默认端口 8081，Ctrl+C 退出）；`03_multi_worker_notes.md` 是速查文档，无需运行。

## 术语表

| 术语 | 统一解释 |
|---|---|
| **bep** | backend proxy，业务代理网关。`bin/be_proxy.py` **带 `-c`** 启动（gateway mode，端口 8080），与 be_center 同源但部署为独立服务 / 进程；负责把请求转发给 bes 等后端。 |
| **be_center** | 服务注册中心 / 配置中心。**同一份** `bin/be_proxy.py` **不带 `-c`** 启动（config_center mode，端口 8060），与 bep 部署为独立服务 / 进程。<br>持权威服务列表，也做 reload 栅栏、T0 推送扇出、metrics 聚合、每日兜底 reload。<br>单次请求热路径不经过它；bep 约每 5s 从它拉取列表。全部 center 不可达、HTTP 非 200、`status != 0` 或返回空列表（无有效结果）时，当前实现会清空本地后端列表，下一轮拉取失败后返回 503 `No available backend servers`（连接被拒很快；请求超时则最多再加 5s）；`05_full_system` 保留 last-good 是标注过的教学改进（详见 [00_design/](00_design/README.md) 两篇文档）。 |
| **bes** | backend service，回测 / 计算服务。`bin/be_service.py` → `core/server/service.py`；Tornado HTTP + C++ 引擎。 |
| **cms** | cache manager service，缓存更新服务。`bin/cache_mgr_service.py`；夜间 `daily_all` 等任务，注册类型 `cache_update`。<br>券商机房的 `cms_syncer` 也以 `cache_update` 注册并参与 reload 栅栏（带 `-siu` 时仅跳过 T0 push）。 |
| **t0_ics** | T0 实时指标计算服务。`bin/t0_ic_service.py`；总部侧计算并对外提供下载端点。<br>不向 be_center 注册，不在 `/api/status` 与 `/metrics` 聚合内。 |
| **nginx** | 外部流量入口。仓库模板按路径分流到 bep / be_center / t0_ics / cms / test_condition，处理超时 / 缓冲 / 静态下载，并对 `/api/register_server` 返回 403。<br>部分上游归档配置缺少该 403 location，依赖应用层鉴权与网络边界（详见 [00_design/](00_design/README.md) 两篇文档）。 |
| **reload 栅栏（reload barrier）** | 等全部存活的 `cache_update` 节点（如主 cms、cms_syncer）完成当晚 `daily_all` 后，统一通知所有 bes 做增量更新（`/api/quote/update_daily`）；提前触发主路径。 |
| **兜底全量 reload** | be_center 每日 **04:00** 定时向所有 bes 下发全量重载（`/api/quote/reload`）。<br>当前代码无条件执行，且每个 be_center 实例各自执行（多实例会重复扇出）。 |
| **node_id** | 稳定实例身份。`NODE_ID` 环境变量优先，否则 hostname；传端口时拼成 `base:port`（`get_node_id`）。<br>容器重启换 IP 时保持不变。 |
| **tasks. 前缀** | Docker Swarm DNS。`tasks.<service>` 返回全部运行任务 IP；服务名本身解析成 1 个 VIP。 |
| **VIP** | Swarm 服务名的虚拟 IP，请求被随机路由到某一任务实例；多实例「每台都要收到上报 / 注册」时不能直接用。 |
| **calc_req_count / request_load_capacity** | 网关记录的单后端在途业务请求数 / 容量上限。`>=` 容量视为 busy，选下一个节点；全忙 / 无节点返回 503。<br>只有计入负载的核心回测路由会累加；参数 / 状态类路由不计数，但仍跳过 busy 节点。 |
| **重试预算（retry budget）** | 令牌桶：上限 100，每次重试耗 1，最终写回响应时回填 0.1（中间重试的 504 不回填）；防故障时重试放大。 |
| **504 / 502 / 503（本项目语义）** | **504**：连接失败、请求传输超时或后端自己返回的 HTTP 504；只对 504 换节点重试。<br>**502**：代理层异常，不重试。<br>**503**：网关侧无可用后端（全 busy 或无节点）。<br>后端业务错误多为 HTTP 200 + `{"status": -1}`，不触发重试；后端非 200 HTTP 状态会原样透传。 |
| **单机多 worker** | 同一台机器上 gunicorn / uvicorn 起多个工作进程，共享监听端口；不是 bep。 |
| **静态 upstream** | nginx `upstream` / 云 LB / K8s Service 里写死或由平台维护的后端列表；节点变动需改配置或依赖平台服务发现。 |
| **WSGI / ASGI** | **WSGI**：Python Web 服务器网关接口标准，Flask 等同步框架走 WSGI（gunicorn 等）。<br>**ASGI**：FastAPI / Starlette 等异步框架走 ASGI（uvicorn 等）。 |
| **主动健康检查 / 被动健康检查** | **主动**：定时探 `/health`（直连服务，不经过 nginx）。<br>**被动**：请求失败后标记摘除（如 nginx `max_fails`）。 |

全模块统一写法：

- 请求链路：`nginx → bep → bes`
- 同源关系：`bep 与 be_center 同源（同一份 be_proxy.py），但部署为独立服务 / 进程 / 端口`
- 热路径：`be_center 不在请求热路径上`（单次请求不查询它）
- 职责边界：`bep 是基础设施侧代理，业务代码仍在 bes 的 handler`

## 常见问题与注意事项

- **bep 是因为用了 Flask / FastAPI / Tornado 吗？** 不是。bep 是基础设施侧代理，业务代码仍在 bes 的 Tornado handler 里；框架只决定进程模型与编程接口，需不需要网关取决于节点数量、动态性、业务负载与协调需求。同规模、同需求下 Flask / FastAPI 一样需要或不需要这一层；Tornado 单机也不需要。
- **gunicorn / uvicorn 多 worker 和 bep 是一回事吗？** 不是。多 worker 解决单机进程并发（共享监听端口）；bep 解决多节点的服务发现、业务负载分流、故障转移与跨节点协调。单机多 worker 在无任何高级需求（无动态成员、无业务语义入口治理、无协调 / 聚合）时不需要引入 bep；有协调 / 聚合或业务语义治理需求时按控制面 / 网关评估。
- **demo 与真实项目是什么关系？** demo 是**教学模拟**，不是逐行复刻：纯标准库、线程内 HTTP 服务、`127.0.0.1` 临时端口、缩短心跳与超时，保留的是控制流与语义（角色路由、在途计数、重试预算、栅栏、聚合），不包含 C++ 引擎、真实行情数据与 Docker Swarm 运维细节；每个 demo 的 docstring 与 [20261221_01_架构拆解与需求映射.md](00_design/20261221_01_架构拆解与需求映射.md) 写明了对应的真实文件与符号。
- **事实校正（以代码为准）**：`quant.core.frame` 的文档与当前代码有若干出入。例如：兜底全量 reload 是每日 **04:00** 无条件执行（`proxy-ha.md` 写的「03:00 + 12h 冷却」已过时）；reload 栅栏的「存活 cms」包含注册为 `cache_update` 的 `cms_syncer`；`t0_ics` 不向 be_center 注册，也不进 `/api/status` 与 `/metrics` 聚合；`/health` 由 be_center 直连服务探测，不经过 nginx；`be_center` 不在单次请求热路径上，但 bep 约每 5s 拉取一次列表，当前实现里全部 center 不可达、HTTP 非 200、`status != 0` 或返回空列表（无有效结果）时会清空本地后端列表，下一轮拉取失败后返回 503 `No available backend servers`（连接被拒很快；请求超时则最多再加 5s），与 `proxy-ha.md` 的「宕机不影响存量转发」相反；`05_full_system` 的 gateway 保留了 last-good 列表，属于教学改进（真实代码会清空本地后端）；`-entmkt` 已弃用。完整清单与依据见 [00_design/](00_design/README.md) 的两篇文档。
- **安全边界**：真实项目 `core/biz_common/auth.py` 的账号写死在代码中；控制面 Basic 鉴权是精确路径白名单，`/api/bes/*`、`/api/cache/*` 等通用转发路由不在其中，可能绕过部分受保护接口。自研网关时请把「路由与方法白名单 + 统一鉴权 + 注册来源限制」作为必做项；细节见 [决策指南](00_design/20261221_02_需要bep吗_决策指南.md) 与 [架构拆解](00_design/20261221_01_架构拆解与需求映射.md)。本模块文档与 demo 不包含任何凭据。
- **运行环境**：本模块要求 Python 3.11+，所有 demo 只用标准库；本机使用 quant311（Python 3.11.18），未在 macOS / Linux 上实测。

### 未实测声明

- 本机 quant311 中未安装 `gunicorn`、`FastAPI`、`uvicorn`、`waitress`，PATH 中也没有 `nginx`（已安装 `tornado`、`httpx`、`prometheus_client`，但本模块 demo 不依赖它们）。因此 [03_multi_worker_notes.md](01_no_bep/03_multi_worker_notes.md)、决策指南与 06 判定建议中的 gunicorn / uvicorn / nginx / K8s / Consul / Nacos / Envoy / MQ / Airflow / Prometheus / Grafana 等外部组件与配置均为**通用示例，未在本机实际执行**。
- 关于 `quant.core.frame` 的部署拓扑、Swarm DNS / VIP、nginx 路由与真实服务运行态，来自代码、部署配置与运维归档的**只读静态核对**，未做 SSH、`docker inspect` 或压测；生产环境残留服务、实际生效的启动参数、上游 nginx 是否已补 `/api/register_server` 403 等，以现场 `docker service ls` / `docker inspect` 为准。
- 阶段 5 的状态聚合、`/metrics` 聚合与 Prometheus 标签行为只在 demo 内模拟；真实 Prometheus 抓取、`honor_labels: true`、CDN / TLS 等外部链路未在本机运行。

## 相关链接（按由浅入深的学习顺序）

| 资源 | 内容 |
|---|---|
| [01_no_bep/README.md](01_no_bep/README.md) | L1 起点：单进程、单机多 worker、静态 upstream |
| [02_registry/README.md](02_registry/README.md) | L2 机制①：心跳注册、拉取列表、健康检查摘除 |
| [03_gateway/README.md](03_gateway/README.md) | L2 机制②：按在途容量分流、故障转移、重试预算 |
| [04_control_plane/README.md](04_control_plane/README.md) | L3 系统①：reload 栅栏、状态广播与 `/metrics` 聚合 |
| [05_full_system/README.md](05_full_system/README.md) | L3 系统②：mini 全系统串联 |
| [06_decision/README.md](06_decision/README.md) | L4 决策：决策工具与自测 |
| [00_design/README.md](00_design/README.md) | L4 复盘：设计文档导航、分析对象与版本、修订记录 |
| [20261221_02_需要bep吗_决策指南.md](00_design/20261221_02_需要bep吗_决策指南.md) | 五问决策树、10 场景、不需要 / 需要的判断、落地清单、自测题、避坑 |
| [20261221_01_架构拆解与需求映射.md](00_design/20261221_01_架构拆解与需求映射.md) | 系统全景、需求 → 能力 → 组件 → 代码证据、去掉 bep 会怎样、事实校正 |
| [../01_ntrade_arch_demo/](../01_ntrade_arch_demo/) | 同系列：ntrade 架构学习 Demo |
