# 02_registry：心跳注册、拉取发现与健康检查摘除

> 阶段 2（L2 机制①，由浅入深路径：01_no_bep → **02_registry** → 03_gateway → 04_control_plane → 05_full_system → 06_decision）：静态 upstream 只认配置文件里的地址；节点会动态上下线、容器会重建换 IP 时，下一步是引入注册中心。本阶段只增加「服务发现」一个概念，对应真实项目的 `be_center`；按业务在途负载分流、故障转移与重试预算见 [03_gateway/](../03_gateway/README.md)。

## 用途

- 承接 [01_no_bep/](../01_no_bep/README.md)：静态清单的短板不是性能，而是「谁在线」要靠人工维护。节点扩缩容、滚动重启、容器重建换 IP 时，入口需要自动感知。
- 本阶段把注册中心的最小闭环跑通：**推**（服务周期注册 + 心跳续期）、**拉**（网关周期拉列表 + 本地缓存）、**健康检查摘除**、**be_center 不在请求热路径上**。负载均衡、重试与控制面留到后续阶段。
- 对应真实项目：`be_center`（`bin/be_proxy.py` **不带 `-c`** 启动，config_center mode）。
- `bep` 与 `be_center` 同源（同一份 `bin/be_proxy.py`），但部署为独立服务 / 进程 / 端口：`bep` 8080 带 `-c` 是 gateway mode（拉列表、转发），`be_center` 8060 不带 `-c` 是 config_center mode（注册表 + 控制面）。本 demo 用 `RegistryServer` 与 `DiscoveryConsumer` 两个类拆开两种角色，便于看清「推 / 拉」边界。
- 学完应能回答：
  - be_center 存什么、节点怎么上下线
  - 没有注销接口时，故障节点怎么被摘除
  - 注册中心挂了，请求还能不能走
  - 已有 K8s / Consul 时还要不要自研

## 机制：推 + 拉 + 健康检查

```text
ServiceNode（模拟 bes） -- POST /api/register_server（每 0.4s 心跳续期）--> RegistryServer（模拟 be_center）
DiscoveryConsumer（模拟 bep） -- GET /api/server/query_server_list（每 0.3s 拉取）--> RegistryServer
RegistryServer 后台线程（每 0.2s）：active_time 超 heartbeat_interval --> GET /health --> 失败摘除
DiscoveryConsumer -- POST /api/compute（只读本地缓存）--> ServiceNode
```

1. **推：注册 + 心跳续期**
   - `Registrar` 线程在服务启动后立即、之后每 `0.4s` 向 `POST /api/register_server` 发注册请求，模拟服务端心跳；线程随服务进程一起结束，没有注销接口。
   - 请求体字段对齐真实 `CServerRegistExecuter._register_to_proxy_server` 的核心字段：`server_protocol`、`server_host`、`server_port`、`server_type`、`node_id`（demo 省略 `request_load_capacity`）。注册响应不检查、不打印，避免每 0.4s 刷屏；首次注册（新节点）由 `RegistryServer` 打印。
   - `RegistryServer` 只做最小校验并写入注册表：
     - `server_type` 必须在 `ALLOWED_SERVER_TYPES` 内，否则返回 400。分析基线 `dev_5.03`（HEAD `1f6e0d02`）中该常量为三类 `("backtest", "cache_update", "proxy")`；其他分支（`master` / `dev` / `inst_rank`，自 `65e2baf8` 起）另含 `"actuator_cms"`。本 demo 按基线三类演示。
     - `server_host` 与 `server_port` 直接取请求字段，不校验内网 IP 字面量、端口范围、`server_protocol` 白名单、`node_id` 类型或 IPv6 格式；正常路径由 `Registrar` 传入合法值。
   - 校验通过后拼出 `server_url`，以 `server_url` 为键写入 `{"server_url", "server_type", "node_id", "active_time"}`。重复注册只刷新 `active_time`，不覆盖已有节点的类型；demo 不保存 `cur_req_count`、`request_load_capacity`。
   - 路由按 HTTP 方法区分：`GET` 返回列表，`POST` 按注册处理；客户端约定使用上述两个路径。
2. **拉：列表 + 本地缓存**
   - `DiscoveryConsumer` 每 `0.3s` GET `/api/server/query_server_list`，按 `server_url` 差量更新本地缓存；成员变化时才打印，避免刷屏。
   - 拉取时跳过 `server_type == "proxy"`（与真实 `_update_servers_from_config_centers` 一致，避免自引用与状态自调用噪声）。
   - 成功条件为 HTTP 200、响应为 JSON 对象且 `status == 0`；demo 不做字段类型、URL 合法性等严格响应形状校验（正常路径响应即可）。
   - 拉取失败（连接失败 / 超时 / 非 200 / `status != 0`）时保留 last-good 缓存，只在正常 → 失败切换时打印一次；成功后清空 `last_pull_error`。本 demo 保留 last-good 是教学改进，真实行为见「注意事项 · 教学改进与事实校正」。
   - `compute()` 按本地缓存的 `backtest` 节点排序轮询，直接 POST `/api/compute`，不查询注册中心；缓存为空时未实现 503 分支（正常演示路径不会触发）。
3. **健康检查摘除**
   - `RegistryServer._health_loop` 后台线程每 `0.2s` 扫描注册表；若 `now - active_time < heartbeat_interval`，说明心跳还新，跳过探活；否则 GET `{server_url}/health`（超时 `0.5s`；真实默认 3s）。
   - 探活返回 200 时保留节点；demo 简化，不刷新 `active_time`（真实 `_check_server_health` 在 200 时调用 `heartbeat()` 续期）。
   - 探活失败（非 200 / 超时 / 连接失败）→ 从注册表移除；consumer 下一次拉取时同步移除。
   - 后台扫描不做逐节点异常捕获；正常路径下 `http_json` 会把连接失败 / 超时 / JSON 解码异常转成失败结果。
4. **不在请求热路径**
   - 设计目标：`be_center 不在请求热路径上` —— 单次业务请求只读 consumer 的本地缓存，不访问注册中心。
   - 真实代码有边界：bep 拉取列表失败时当前实现会清空本地后端并短暂 503；本 demo 保留 last-good 缓存是教学改进，完整对比写在「注意事项 · 教学改进与事实校正」。

| 参数 | 真实项目默认 | 本 demo | 依据 |
|---|---|---|---|
| 心跳 / 注册周期 | 10s | 0.4s | `heartbeat_interval=10`；`CServerRegistExecuter` 按此间隔续期 |
| 健康检查 / 拉取周期 | 5s（`heartbeat_interval / 2`） | 注册中心 `0.2s`<br>consumer `0.3s` | `CBackendServerManager.health_check_interval`<br>config_center 与 gateway 两种模式的 `WorkFunc` 各走一支 |
| 探活超时 | 3s | 0.5s | `_check_server_health` GET `/health` |
| 列表拉取超时 | 5s | 0.5s | `_update_servers_from_config_centers` GET `/api/server/query_server_list` |
| 节点类型 | 基线 `dev_5.03`：三类白名单 `backtest` / `cache_update` / `proxy`<br>其他分支（`master` / `dev` / `inst_rank`，65e2baf8 起）另含 `actuator_cms` | 白名单保留三类，只用 `backtest` 注册 | `ALLOWED_SERVER_TYPES`；本模块事实以基线 `dev_5.03` 为准 |

## 内容

| 文件 | 说明 |
|---|---|
| [01_heartbeat_registry.py](01_heartbeat_registry.py) | 纯标准库可运行 demo：4 个逻辑组件 + 4 个演示场景；约 4 秒跑完并自动清理，无内置 Checker / 自检计数 |

| 类 | 模拟谁 | 关键职责 |
|---|---|---|
| `RegistryServer` | `be_center`（注册表部分） | `POST /api/register_server`、`GET /api/server/query_server_list`、后台探活摘除；`Lock` 保护共享 `_servers` |
| `ServiceNode` | `bes` 计算节点 | `/health`、`/api/status`、`/api/compute`；`stop()` 模拟进程退出（不发注销） |
| `Registrar` | `CServerRegistExecuter` | 周期 POST 注册（每 0.4s，兼作心跳）；响应不检查 / 不打印 |
| `DiscoveryConsumer` | `bep` 的拉取与转发 | 周期拉列表、差量更新缓存、列表变化打印；`compute()` 用缓存排序轮询转发 |

## 运行

仅用标准库，需要 Python 3.11+；本机用 quant311（`/d/ProgramData/anaconda3/envs/quant311/python.exe`，Python 3.11.18）验证通过。只监听 `127.0.0.1` 临时端口，无人工输入，全程约 4 秒（本机实测 4.1~4.2 秒），结束后自动清理线程与服务。

```bash
# 在仓库根目录 pycookbook/ 下执行（Git Bash）
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"
"$PY" 11_projects/02_bep_gateway_arch_demo/02_registry/01_heartbeat_registry.py
"$PY" 11_projects/02_bep_gateway_arch_demo/02_registry/01_heartbeat_registry.py --help

# 或进入本目录后运行
cd 11_projects/02_bep_gateway_arch_demo/02_registry
"$PY" 01_heartbeat_registry.py
"$PY" 01_heartbeat_registry.py --help
```

- `--help` 查看脚本说明；脚本启动时把 stdout / stderr 统一为 UTF-8，Windows 下重定向到文件或管道时中文不乱码。
- 正常结束时退出码 0、stderr 为空；没有内置自检计数，最后打印 `[清理] 所有逻辑节点、consumer、registry 已停止；线程与端口已释放`。
- 演示结束后不保留后台线程与端口；`finally` 会逐个停止 consumer、节点与注册中心。

## 演示

每行格式为 `[t= 1.52s] [标签] 内容`，`t` 是相对启动的秒数。四个场景如下：

| 编号 | 场景 | 关键输出 | 说明 |
|---|---|---|---|
| ① | 启动 registry + A + B | `Registry 新节点注册` 两条<br>`Consumer 拉取服务列表（共 2 个）`<br>`[场景①] registry=[A, B] consumer=[A, B]；compute → served_by=A HTTP 200` | 推注册 + 心跳续期；consumer 周期拉列表并缓存；compute 只读缓存转发 |
| ② | 停 B（不发注销） | `Node-B 已停止（...无注销请求）`<br>约 1~2s 后 `节点 quant_bes.B:... 心跳超时（... > 1.0s）且 /health 探活失败 → 摘除`<br>consumer 下一次拉取后列表只剩 A | B 心跳停止 → `active_time` 过期 → 探活失败摘除；A 每 0.4s 续期，心跳未过期所以跳过探活、继续保留 |
| ③ | 启动 C | `Registry 新节点注册: quant_bes.C:...`<br>`Consumer 拉取服务列表（共 2 个）` 出现 C<br>`[场景③] C 启动 0.3s 后发现: [A, C]` | 新节点首次注册，consumer 下一次拉取自然发现；无需改网关配置 |
| ④ | 停 registry | `Registry 注册中心已停止（不再接受注册与列表查询）`<br>`Consumer 拉取注册中心失败（连接失败/超时）→ 保留 last-good 缓存（2 个）`<br>两次 `compute` 分别落到 C、A，均 `served_by=... HTTP 200`<br>随后打印【事实校正】与结论 | 数据面不依赖注册中心（保留缓存前提下）；新节点上下线感知已停止；真实代码差异见下方【事实校正】 |

关键输出摘录（端口与时间为一次实际运行的值，每次运行略有差异）：

```text
[t= 0.00s] [Registry] 注册中心启动: http://127.0.0.1:52252（heartbeat=1.0s）
[t= 0.00s] [Node-A] 启动: http://127.0.0.1:52253（node_id=quant_bes.A:52253）
[t= 0.00s] [Node-B] 启动: http://127.0.0.1:52254（node_id=quant_bes.B:52254）
[t= 0.00s] [Registry] 新节点注册: quant_bes.A:52253 type=backtest url=http://127.0.0.1:52253
[t= 0.00s] [Registry] 新节点注册: quant_bes.B:52254 type=backtest url=http://127.0.0.1:52254
[t= 0.00s] [Consumer] 拉取服务列表（共 2 个）: ['quant_bes.A:52253', 'quant_bes.B:52254']
[t= 0.06s] [场景①] registry=['quant_bes.A:52253', 'quant_bes.B:52254'] consumer=['quant_bes.A:52253', 'quant_bes.B:52254']；compute → served_by=A HTTP 200
[t= 0.06s] [Node-B] 已停止（模拟进程退出：心跳停止、/health 不再响应；无注销请求）
[t= 1.53s] [Registry] 节点 quant_bes.B:52254 心跳超时（1.02s > 1.0s）且 /health 探活失败 → 摘除
[t= 1.56s] [Consumer] 拉取服务列表（共 1 个）: ['quant_bes.A:52253']
[t= 1.58s] [场景②] B 停止 1.52s 后 registry=['quant_bes.A:52253'] consumer=['quant_bes.A:52253']
[t= 1.58s] [Node-C] 启动: http://127.0.0.1:63594（node_id=quant_bes.C:63594）
[t= 1.59s] [Registry] 新节点注册: quant_bes.C:63594 type=backtest url=http://127.0.0.1:63594
[t= 1.88s] [Consumer] 拉取服务列表（共 2 个）: ['quant_bes.A:52253', 'quant_bes.C:63594']
[t= 1.89s] [场景③] C 启动 0.31s 后发现: ['quant_bes.A:52253', 'quant_bes.C:63594']
[t= 1.94s] [Registry] 注册中心已停止（不再接受注册与列表查询）
[t= 2.70s] [Consumer] 拉取注册中心失败（连接失败/超时）→ 保留 last-good 缓存（2 个）: ['quant_bes.A:52253', 'quant_bes.C:63594']
[t= 2.75s] [场景④] 拉取失败（连接失败/超时）仍保留缓存: ['quant_bes.A:52253', 'quant_bes.C:63594']
[t= 2.77s] [场景④] compute #1 → served_by=C HTTP 200
[t= 2.77s] [场景④] compute #2 → served_by=A HTTP 200

【事实校正】真实 CBackendServerManager._update_servers_from_config_centers
  汇总各 center 结果：全部不可达 / 非 200 / status != 0 / 返回空列表 → 并集为空 →
  本地 server_map、backtest_servers 被清空；下一次拉取失败后 bep 返回 HTTP 503
  （No available backend servers）。“be_center 不在请求热路径上”只在拉取成功且列表
  非空时成立；本 demo 保留 last-good 是教学改进，自研需补重试、缓存与降级。
结论：周期注册 + 拉列表缓存支撑动态发现；无注销靠心跳过期 + /health 摘除；有 K8s / Consul / Nacos / 云 LB 时不必自研。
[t= 3.27s] [Node-A] 已停止（模拟进程退出：心跳停止、/health 不再响应；无注销请求）
[t= 4.06s] [Node-C] 已停止（模拟进程退出：心跳停止、/health 不再响应；无注销请求）
[t= 4.06s] [清理] 所有逻辑节点、consumer、registry 已停止；线程与端口已释放
```

- ② 中 B 从被停到被摘除约 1~2s（本机实测约 1.5s）：B 最后一次心跳距进程退出最多 0.4s，过 `heartbeat_interval=1.0s` 后才探活，再加上检查、探活超时（本机对已关闭端口可能等到 0.5s）与 consumer 拉取周期。真实默认 10s 心跳 + 5s 检查 + 3s 探活超时，节点死亡到被摘除约在 10~18s 量级（按代码与配置静态推断，未在 Swarm 实测）。
- ④ 中两次 compute 的顺序由本地缓存排序与轮询 offset 决定：① 已用掉一次（命中 A），④ 依次命中 C → A；结论不依赖固定顺序，实际输出以 `served_by` 为准。
- 脚本没有内置 Checker / 自检计数；关键结果通过各场景日志与【事实校正】呈现，退出码 0 表示演示正常完成（任一 compute 失败时返回 1）。
- 脚本没有 `bad server_type` / 外网 `server_host` 等坏输入演示；`server_type` 白名单校验仍在 `RegistryServer.handle` 中生效。

## 对应真实项目

| 本 demo | 真实项目（`quant.core.frame/` 下） | 说明 |
|---|---|---|
| `Registrar` | `quant.public/nquant/qbase/common/biz_util.py`：`CServerRegistExecuter`（`_register_to_proxy_server`、`WorkFunc`） | 服务侧线程周期注册；真实会把 config_center 域名解析为全部 IP 逐个 POST，并带 internal Basic 鉴权头；demo 只用 `127.0.0.1`，省略 `request_load_capacity` 字段与日志 |
| `RegistryServer.handle`（POST 分支） | `core/server/proxy.py`：`RegisterServerHandler`、`ALLOWED_SERVER_TYPES`、`is_internal_server_host` | 真实校验白名单、端口必填与内网 IP 字面量并拼 `server_url`；demo 只保留 `server_type` 白名单（非法返回 400） |
| 注册表与心跳续期 | `core/server/proxy.py`：`CBackendServerManager.register_server`、`CBackendServer.heartbeat` | 新节点入库；已存在则刷新 `active_time`；直连注册默认忽略类型变更（发现路径 `allow_type_update=True` 才纠正）。demo 只存 `server_url`、`server_type`、`node_id`、`active_time` |
| `GET /api/server/query_server_list` | `core/server/proxy.py`：`QueryServerListHandler` | 真实返回 `servers`（`server_url`、`server_type`、`cur_req_count`、`request_load_capacity`、`active_time`、`node_id`）与 `total_count`；demo 返回记录子集 `servers`，无 `total_count` |
| `RegistryServer._health_loop` | `core/server/proxy.py`：`CBackendServerManager._health_check_servers`、`_check_server_health`、`_remove_server`、`WorkFunc` | 心跳未过期跳过；过期后 GET `/health`（真实 3s 超时）；失败移除。`WorkFunc` 中 config_center 模式走健康检查，gateway 模式走拉列表。demo 探活成功不刷新 `active_time`（真实 200 时会 `heartbeat()`） |
| `DiscoveryConsumer._loop` / `_pull_once` | `core/server/proxy.py`：`CBackendServerManager._update_servers_from_config_centers` | gateway 模式 `WorkFunc` 每 `health_check_interval`（= 心跳 / 2）调用；GET 列表 5s 超时；跳过 `proxy`；差量更新本地 `server_map`；透传 `node_id`。demo 只判 HTTP 200 与 `status == 0`，放宽响应校验 |
| `DiscoveryConsumer.compute` | `core/server/proxy.py`：`BacktestForwardProxy._do_forward`、`CBackendServerManager.get_next_backtest_server` | 用本地 `backtest` 节点选节点转发，不查 be_center；业务负载、busy 跳过、504 重试与预算见 [03_gateway/](../03_gateway/README.md) |
| `node_id = quant_bes.{name}:{port}` | `quant.public/nquant/qbase/common/util.py`：`get_node_id` | `NODE_ID` 环境变量优先，否则 hostname，传端口时拼 `:port`；用于 reload 栅栏比对与 `/metrics` 的 `instance` 标签 |

- 分析基线：`quant.core.frame` 的 `dev_5.03` 分支（HEAD `1f6e0d02`，2026-12-16，2026-12-21 查阅）。分支差异：`master` / `dev` / `inst_rank` 分支（自 `65e2baf8` 起）在 `ALLOWED_SERVER_TYPES` 中增加 `actuator_cms`；除该差异外，注册 / 发现 / 健康检查机制一致。
- `bep` 与 `be_center` 同源（同一份 `bin/be_proxy.py`），但部署为独立服务 / 进程 / 端口：真实项目由 `bin/be_proxy.py` 的 `-c/--config_centers` 是否为空决定角色；本 demo 拆成两个类是为了教学清晰，不是真实部署形态。
- 真实 `be_center` 还承担 reload 栅栏、T0 推送扇出、`/metrics` 聚合与每日 04:00 兜底全量 reload（见 [04_control_plane/](../04_control_plane/README.md)）；gateway 还会以 `server_type="proxy"` 自注册到 be_center（供 `/metrics` 聚合、健康检查与状态查询，gateway 拉列表时跳过 proxy）。本 demo 只覆盖发现这一层。
- 本 demo 的生产边界刻意从简：注册校验只剩 `server_type` 白名单；`RegistryServer.handle` 按 HTTP 方法区分 GET / POST 而非路径路由；`ServiceNode.handle` 非 `/health` 的 GET 统一按 `/api/status` 返回；不含 `query_server_list` 的 `total_count`、容量字段、坏输入 400/403 演示、坏中心响应严格校验与逐节点异常捕获。

## 能用 Consul / K8s 时不必自研

只需要「服务注册 + 心跳 + 健康摘除 + 发现列表」时，优先用现成基础设施，不要自研注册中心：

| 现成方案 | 提供什么 | 适用与注意 |
|---|---|---|
| Kubernetes Service / EndpointSlice + readinessProbe | 控制器按标签维护后端 IP；未就绪实例自动从 Endpoints 摘除；Ingress / 云 LB 按 Service 转发 | 已在 K8s 上首选；Ingress / 网关具体能力取决于 controller 与云实现 |
| Consul | 服务注册、TTL / HTTP 健康检查、DNS / HTTP 服务发现、KV | 需要部署与维护 Consul 集群；服务需接入 agent 或 HTTP API |
| Nacos / Eureka | 注册中心（Nacos 兼配置中心） | 适合已有 Java / 微服务体系 |
| 云 LB 后端组 + 健康检查 | 多机入口、主动 / 被动健康检查 | 通常只按实例 / 端口注册，缺 `server_type`、容量等业务元数据 |
| etcd + 自写租约 / watch | 强一致 KV 底座 | 不是开箱即用的发现服务，租约、健康检查、列表接口都要自己实现 |

- 上表为通用方案说明，**未在本机实测**（本机未运行这些组件，仅对照资料与常识整理）。
- 真实项目自研 `be_center` 的原因不是「需要心跳注册」本身，而是注册表与业务控制面绑定，以及部署环境没有现成平台发现：
  - 注册元数据含业务字段：`server_type`、`request_load_capacity`、`node_id`。
  - 同一份 `be_proxy.py` 代码还承担 reload 栅栏、每日 04:00 兜底、T0 推送扇出、`/api/status`、`/metrics` 聚合与日志门面；部署时 be_center 做注册表与控制面调度，gateway 做入口转发与聚合查询。
  - 需要按业务语义选节点（在途容量、重试预算），通用 LB 不直接提供。
  - 部署环境是自建 Docker Swarm，未接入 K8s / Consul 等平台发现。
- 这些是**从代码反推的能力需求**；仓库内没有「为什么不用 Consul / K8s」的选型记录，不能断言当时的决策原因。新项目若已在 K8s 上，优先用 Service + readinessProbe + Ingress；非 K8s 但能引入中间件，优先 Consul / Nacos；只有「无平台 + 业务语义强相关」时才考虑自研轻量注册中心。完整判断见 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md)。

## 注意事项

- **教学改进与事实校正（必读）**：④ 中 consumer 在拉取失败时保留 last-good 缓存，是为了演示「be_center 不在请求热路径上」的设计目标，**不是真实代码当前行为**。
  - 真实 `CBackendServerManager._update_servers_from_config_centers` 把各 `config_center` 的结果汇总为并集；当全部 center 不可达、HTTP 非 200、`status != 0` 或返回空列表（无有效结果）时，`all_servers_from_centers` 为空，随后 `servers_to_remove = current_servers - all_servers_from_centers` 会把本地 `server_map`、`backtest_servers` 全部清空；多 center 时单台失败，也会移除该台独有的节点。
  - gateway 模式 `WorkFunc` 每 `health_check_interval = heartbeat_interval / 2`（默认 5s）拉一次；be_center 全挂后下一次拉取失败就会清空本地列表，之后 `BacktestForwardProxy._do_forward` 走无后端分支，返回 HTTP 503 `{"status": -1, "msg": "No available backend servers", "data": {}}`（若连接超时，还要叠加单次拉取的 5s 超时）。
  - 因此「`be_center 不在请求热路径上`」只在拉取成功且列表非空的窗口内成立；旧文档「be_center 宕机不影响存量转发」不准确。自研生产版必须补 last-good 缓存、失败重试 / 退避与降级，并明确多 center 合并策略。
  - 本 demo 的 `DiscoveryConsumer` 只处理正常拉取与失败保留 last-good；`compute()` 未实现缓存为空时的 503 分支，也没有多 center 合并逻辑。
- **demo 是教学模拟**：
  - 逻辑节点是线程内 `ThreadingHTTPServer`，不是独立进程或容器。
  - 只注册 `backtest` 类型，单注册中心；无 Basic 鉴权，无业务负载 / 重试 / 栅栏 / 聚合；路由按 HTTP 方法简化分发（`RegistryServer` 的 GET 一律返回列表、POST 一律按注册处理；`ServiceNode` 的 GET 只有 `/health` 与其余一律按 `/api/status`）。
  - 本 demo 缩短为：注册 0.4s / 心跳 1.0s（真实心跳 10s）、健康检查 0.2s / 拉取 0.3s（真实 5s）、探活超时 0.5s（真实 3s）、拉取超时 0.5s（真实 5s）、compute 超时 1.5s。
  - 本 demo 校验从简：注册只校验 `server_type` 白名单（基线三类）；consumer 拉取与转发只判 HTTP 200 与 `status == 0`；不校验内网 IP、端口范围、协议、`node_id` 类型、URL / 字段类型、坏注册中心响应形状；正常路径跑通即可。
- **注册校验的真实边界**：真实 `RegisterServerHandler` 只校验 `server_type` 白名单、`server_port` 非空、`server_host` 为内网 / 回环 IP 字面量。
  - 真实代码未对 `server_protocol` 做白名单，也未校验 `server_port` 为合法整数范围（只判 `not server_port`，字符串 / bool / 负数 / 越界整数都可能被接受）、`node_id` 类型。
  - 真实 `is_internal_server_host` 使用 `ip.is_private or ip.is_loopback`，`0.0.0.0`、链路本地、IPv6 私网等也会被接受。
  - 本 demo 只保留 `server_type` 白名单（非法返回 400），不实现上述真实校验，也没有协议 / 端口范围 / `node_id` / 外网 host 等补充校验；这些属于生产加固项，建议真实代码在新版本中补齐：协议白名单、端口 1..65535 整数、`node_id` 非空字符串、网段白名单与 IPv6 规范处理。
- **异常边界与线程安全（demo 简化）**：
  - `http_json` 把 `HTTPError` 转为 `(状态码, {})`，把连接失败 / 超时 / JSON 解码异常（`OSError`、`ValueError`）转为 `(None, None)`；不校验 URL 字面量。
  - `RegistryServer` 的 `_servers` 与 `DiscoveryConsumer` 的 `_cache` 用 `Lock` 保护；`ServiceNode.served_count` 未加锁（演示为串行请求）。
  - 后台健康检查、注册与拉取循环没有逐轮 / 逐节点异常捕获；拉取响应只判 HTTP 200 与 `status == 0`，未对 `data["servers"]` 字段做形状兜底，坏响应可能抛错（本 demo 不演示坏响应）。
  - 没有响应解析、ID 格式化等额外 Helper；失败状态机只保留 `last_pull_error`；注册失败不打印，成功恢复也不额外打印。
  - 真实服务与自研生产版应补异常边界、坏输入校验、严格响应解析与线程安全计数。
- **鉴权边界**：
  - 真实 `POST /api/register_server` 在 `AUTH_EXACT_PATHS` 内，需要 Basic 鉴权（internal 账号），注册服务携带鉴权头。
  - 列表查询 `/api/server/query_server_list` 不在 Basic 鉴权清单，依赖网络边界。
  - 仓库 nginx 模板对 `= /api/register_server` 返回 403；部分上游归档配置缺少该 location，依赖应用层鉴权与网络边界，上线前应核对实际 nginx 配置。
  - 本 demo 无鉴权。
- **多实例与 Swarm**：
  - 真实 `CServerRegistExecuter` 把 config_center 域名解析为全部 IP 后逐 IP 注册；配置成 `tasks.be_center:8060` 才能让每个 be_center 实例都收到注册，写服务名 `be_center` 会走 VIP 只随机落一台，导致各实例视图残缺。
  - 多 be_center 时栅栏状态、04:00 兜底各自独立，见 [04_control_plane/](../04_control_plane/README.md)。本 demo 是单注册中心，不演示多实例。
- **未实测声明**：
  - 本 demo 已用 quant311 在 Windows 本机实际运行验证（仅 `127.0.0.1`，最终版本多次运行约 4.1~4.2 秒，退出码 0、stderr 为空，`--help` 正常）。
  - K8s / Consul / Nacos / etcd / 云 LB 为通用方案说明，未在本机实测。
  - `quant.core.frame` 的部署拓扑、Swarm 摘除时延与 nginx 实际配置来自代码 / 配置 / 运维归档的静态核对，未做 SSH 或 `docker inspect`。

## 相关链接

| 资源 | 内容 |
|---|---|
| [01_heartbeat_registry.py](01_heartbeat_registry.py) | 本阶段可运行 demo |
| [../README.md](../README.md) | 模块总览：结论速览、学习路线、术语表、常见问题 |
| [../01_no_bep/README.md](../01_no_bep/README.md) | 上一阶段：没有 bep 的常规部署（单进程 / 多 worker / 静态 upstream） |
| [../03_gateway/README.md](../03_gateway/README.md) | 下一阶段：按在途容量分流、busy 跳过、故障转移与重试预算 |
| [../04_control_plane/README.md](../04_control_plane/README.md) | 控制面：reload 栅栏、状态广播、`/metrics` 聚合与稳定 `node_id` |
| [../00_design/20261221_02_需要bep吗_决策指南.md](../00_design/20261221_02_需要bep吗_决策指南.md) | 什么时候需要 / 不需要 bep：五问决策树、10 场景、避坑清单 |
