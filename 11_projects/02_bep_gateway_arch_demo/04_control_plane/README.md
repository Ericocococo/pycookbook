# 04 控制面：跨节点协调与统一视角

> 阶段 4（L3 系统①）：承接 [03_gateway/](../03_gateway/README.md) 的“选节点与重试”，本阶段只增加「跨节点协调与统一视角」一个概念：reload 栅栏、04:00 兜底、状态广播、`/metrics` 聚合与稳定 `node_id`；下一阶段 [05_full_system/](../05_full_system/README.md) 把它们装进 mini 全系统。

## 用途

`02_registry` 解决“节点怎么注册、网关怎么知道谁在”，`03_gateway` 解决“请求怎么选节点、怎么重试”。
到了多节点协作，还有两类单靠请求转发解决不了的问题：

- **跨节点协调**：夜间 cms 数据没算完，不能让 bes 提前更新；要等全部存活 cms 完成后，由入口统一通知所有 bes。还需要一个每日兜底，修正增量更新覆盖不到的历史回填和因子版本变化。
- **统一视角**：运维不想逐台登录或直连每个容器；要一个入口看到全部节点状态、一个地址抓全部指标。而且容器重建换 IP 后，监控序列不能断。

本目录用两个纯标准库 demo 演示这两件事，对应 quant.core.frame 里 `core/server/proxy.py`
提供的控制面能力（reload 栅栏、04:00 兜底、广播、`/api/status`、`/metrics` 聚合、稳定 `node_id`）。
bep 与 be_center 同源（同一份 `bin/be_proxy.py`），但部署为独立服务 / 进程 / 端口：bep 8080 带 `-c`，
be_center 8060 不带 `-c`。reload 栅栏、04:00 兜底与 `/metrics` 聚合由 be_center（config_center 角色）执行，
`/api/status`、`/api/bes/*` 经 nginx 到 bep（gateway 角色）执行。
真实项目路径在本目录文档里都相对于 `quant.core.frame/`。

## 文件与运行

| 文件 | 演示什么 | 对应真实能力 |
|---|---|---|
| [01_reload_barrier.py](01_reload_barrier.py) | 单中心栅栏<br>cms 摘除<br>VIP 与 `tasks.` 多中心对比<br>04:00 兜底 | `CReloadBarrier`<br>`report_reload_done`<br>`CDailyReloadTaskScheduler`<br>`_report_reload_barrier` |
| [02_broadcast_status_metrics.py](02_broadcast_status_metrics.py) | `/api/bes/*` 广播<br>`/api/status` 聚合<br>`/metrics` 聚合<br>重建换 IP 的稳定身份 | `BesBroadcastProxy`<br>`BackendStatusProxy`<br>`aggregate_metrics_text`<br>`relabel_prometheus_text`<br>`get_node_id` |

两个 demo 只用标准库，用线程内 HTTP 服务 + `127.0.0.1` 临时端口模拟多节点；运行后按 ①②③ 打印关键结果行与一句结论，
不内置自检清单、也不用 `assert` 中断演示，正常结束退出码为 0。Python 3.11+ 即可运行（本地用 quant311 环境验证，
Python 3.11.18；换机器可用任意 3.11+ Python，或改 `PY` 路径）。

以下命令在仓库根目录 `pycookbook/` 下执行（Git Bash）：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"   # 或任意 Python 3.11+
"$PY" 11_projects/02_bep_gateway_arch_demo/04_control_plane/01_reload_barrier.py
"$PY" 11_projects/02_bep_gateway_arch_demo/04_control_plane/02_broadcast_status_metrics.py

# 或进入本目录后运行
cd 11_projects/02_bep_gateway_arch_demo/04_control_plane
"$PY" 01_reload_barrier.py
"$PY" 02_broadcast_status_metrics.py
```

- 脚本启动时把 stdout / stderr 统一为 UTF-8（Windows 下重定向到文件或管道时中文不乱码）。
- 无需命令行参数；进入本目录后 `"$PY" 01_reload_barrier.py --help` 或 `"$PY" 02_broadcast_status_metrics.py --help` 查看脚本说明（在仓库根目录则加对应相对路径前缀）。
- 本机实测耗时（quant311，Windows，各运行两次）：01 约 0.4 秒（0.37~0.43s），02 约 0.4 秒（0.35~0.47s）；临时端口每次随机，把 `127.0.0.1:<端口>` 统一替换为 `127.0.0.1:PORT` 后两次输出一致；两个脚本退出前都会打印清理行。

## 01：夜间 reload 栅栏与 04:00 兜底

### 演示的场景

- **① 单中心正常路径（2 cms + 3 bes）**：cms-hq-1 先上报 → `triggered=False`、`pending=[quant_cms.node-hq-2:8070]`，不触发；cms-hq-2 上报后集齐 → 触发一次，3 台 bes 的 `last_update_date` 都变成当天；cms-hq-1 再重复上报 → `triggered=False`，bes 的 `update_daily` 次数仍为 x1。
- **① 补充：cms 下线被摘除**：跨天后把 cms-hq-2 从 C1 注册表移除，live 名单缩成 `[quant_cms.node-hq-1:8070]`；cms-hq-1 单独上报即集齐触发。
- **② 多中心：VIP 坑与 `tasks.` 逐 IP 对比**：
  - 两个 center（C1/C2）各自在进程内存维护栅栏状态；路径 A 用固定顺序（cms-hq-1 → C1、cms-hq-2 → C2）模拟 VIP 每次只落到一台，两边各缺一台、都 pending，3 台 bes 当日 `update_daily` 次数为 `[0, 0, 0]`，当前日期永不触发，只能等 04:00 兜底。
  - 路径 B 模拟 `-c http://tasks.be_center:8060`，cms 把域名解析成全部 IP 逐个上报：C2 收到 cms-hq-1 时已集齐并触发，C1 收到 cms-hq-2 时集齐并触发，随后 cms-hq-2 再上报 C2 时因已触发而跳过；3 台 bes 各收到 2 次 `update_daily`，出现重复扇出。
- **③ 04:00 兜底全量 reload**：新的一天仅 cms-hq-1 上报 C1（pending cms-hq-2，未触发）；C1 调用兜底方法无条件向 3 台 bes 下发全量 reload（`/api/quote/reload`）；C2 再执行一遍，每台 bes 当日 `reload` 次数为 `[2, 2, 2]`。

**关键输出摘录**（端口每次随机，用 `PORT` 代替，`...` 表示省略重复行）：

```text
① 单中心：全部存活 cms 上报后才触发（date=2026-12-18）
    [C1] 收到上报 date=2026-12-18 来自=quant_cms.node-hq-1:8070 | live=['quant_cms.node-hq-1:8070', 'quant_cms.node-hq-2:8070'] pending=['quant_cms.node-hq-2:8070']
    [C1] 不触发（未集齐）
  [cms-hq-1] -> C1: HTTP 200 triggered=False pending=['quant_cms.node-hq-2:8070']
    [C1] 收到上报 date=2026-12-18 来自=quant_cms.node-hq-2:8070 | live=['quant_cms.node-hq-1:8070', 'quant_cms.node-hq-2:8070'] pending=[]
    [C1] 栅栏集齐（2 台 cms）-> 向 3 台 bes 下发 update_daily(days=1)
    [bes-hq-1] update_daily(days=1) -> last_update_date=2026-12-18
    ...
  [cms-hq-2] -> C1: HTTP 200 triggered=True pending=[]
  [bes-hq-1] last_update_date=2026-12-18 last_full_reload_date=None | 2026-12-18: update_daily x1, reload x0
  ...
    [C1] 不触发（已触发）
  [cms-hq-1] -> C1: HTTP 200 triggered=False pending=[]
  结论①: 2 台 cms 都上报后只触发一次；重复上报（triggered=False）不重复下发

② 多中心：VIP 随机分流 -> 各自 pending；tasks. 逐 IP 上报 -> 各自集齐
  路径 A（VIP）: 每次上报只落到 C1 或 C2 一台
    cms-hq-1 上报 -> C1
  ...
  [cms-hq-1] -> C1: HTTP 200 triggered=False pending=['quant_cms.node-hq-2:8070']
    cms-hq-2 上报 -> C2
  ...
  [cms-hq-2] -> C2: HTTP 200 triggered=False pending=['quant_cms.node-hq-1:8070']
  bes 在 2026-12-21 的 update_daily 次数：[0, 0, 0]（两边都缺一台，不触发）
  路径 B（tasks. 逐 IP）:
  ...
  [cms-hq-1] -> C2: HTTP 200 triggered=True pending=[]
  ...
  [cms-hq-2] -> C1: HTTP 200 triggered=True pending=[]
  ...
  [cms-hq-2] -> C2: HTTP 200 triggered=False pending=[]
  bes 在 2026-12-21 的 update_daily 次数：[2, 2, 2]（C1/C2 各触发一次 -> 重复扇出）
  结论②: 状态各自在内存，VIP 永远集不齐；逐 IP 能集齐但会重复扇出

③ 04:00 兜底：不看栅栏状态，每个 center 各跑一遍（date=2026-12-22）
    [C1] 04:00 兜底: 无条件向 3 台 bes 下发 /api/quote/reload
    [bes-hq-1] reload -> last_full_reload_date=2026-12-22
  ...
    [C2] 04:00 兜底: 无条件向 3 台 bes 下发 /api/quote/reload
    ...
  bes 在 2026-12-22 的全量 reload 次数：[2, 2, 2]（多实例各自兜底 -> 重复下发）
  结论③: 兜底无条件执行；多实例会各下发一轮
```

### 栅栏规则（对应真实代码）

- **触发条件**：live 名单是注册表里 `server_type == "cache_update"` 的 `node_id` 集合；仅当 `not triggered and live and not pending` 时触发；空 live 名单永不触发。
- **跨天重置**：上报的 `date` 与当前 `reload_barrier_date` 不同时，清空已上报集合与已触发标记。
- **上报身份**：payload 带 `node_id`；`CReloadBarrier` 优先取 `node_id`，缺省回退请求源 IP，与注册时的 `node_id` 同口径比对，规避 NAT/overlay 下源 IP 与注册自报 IP 不一致。
- **上报时机**：`bin/cache_mgr_service.py` 的 `_make_submit_func` 给 `daily_all` 注册 `on_done`；仅当结果 `status` 为 `success` 或 `partial_failure` 才调用 `_report_reload_barrier`，失败状态跳过上报。
- **逐 IP 上报**：`_report_reload_barrier` 用 `resolve_with_socket`（`socket.gethostbyname_ex`）解析每个 config_center 域名，向解析出的每个 IP `POST /config_center/reload_barrier`，timeout=10s，带 internal Basic 鉴权，best-effort（异常只记日志）。解析失败时退化为直连域名。
- **触发动作**：`report_reload_done` 先把 `reload_barrier_triggered` 置 True，`CReloadBarrier` 再同步 await `reload_proxy_server(mode="daily", days=1)`，向全部 `backtest` 节点 `POST /api/quote/update_daily`（body `{"days": 1}`，timeout 300s）。
- **响应格式**：`{"status": 0, "msg": "success", "data": {"triggered": bool, "pending": [...]}}`；payload 里的 `server_port` 在 be_center handler 中未使用。
- **每日兜底**：`CQuantProxyServer` 仅在 config_center 模式挂 `CDailyReloadTaskScheduler(task_hour=4, task_minute=None)`；`execute` 调 `reload_proxy_server(request_interval=15, mode="full")`，向全部 bes `POST /api/quote/reload`（空 body，timeout 30s），不检查栅栏状态。`request_interval=15` 用来错开各台全量 reload 期间数据不完整的窗口。

### 真实代码里的边界与坑

- **live 包含 cms_syncer**：凡是注册为 `cache_update` 的节点都算。带 `-siu` 的 `cms_syncer` 同样带 `-c http://tasks.be_center:8060`，也注册并上报，live 名单不只主 cms（券商机房通常是 cms 8070 与 cms_syncer 8071 两个身份；单 manager 测试环境可能把 cms_syncer 注释掉，以实际注册表为准）。
- **先置 triggered 再扇出**：触发标记在 `report_reload_done` 返回前就置 True；随后同步 await 整个 `update_daily` 扇出。cms 上报请求 timeout 只有 10s，可能先超时但 be_center 仍在执行；扇出异常不回滚 triggered，当天只剩 04:00 兜底。
- **没有 per-bes 的 ack 与重试**：`batch_operate_server` 只收集各台响应，单台失败不影响整体，也不会重试。bes 端 `reload` 进行中返回 HTTP 200 跳过，`update_daily` 进行中或引擎忙返回 HTTP 500。
- **死亡 cms 的摘除窗口**：健康检查每轮约 5s（`health_check_interval = heartbeat_interval / 2`，默认心跳 10s），对 `active_time` 超过心跳间隔的节点探 `/health`（3s 超时）。若某台 cms 已死、其他 cms 上报后健康检查才把它摘除，pending 会变空，但不会自动补触发——没有新的上报事件就不会再评估，只能等 04:00 兜底。
- **多实例兜底重复**：`be_center` 在部署上是多实例（global）；每个实例都构造自己的 `CDailyReloadTaskScheduler`，04:00 各自向全部 bes 下发全量 reload。`CDailyTaskScheduler.WorkFunc` 每 5s tick，在 04:00-04:59 期间执行一次（若 04:00-04:59 之间启动也会立即执行）；`execute` 返回 False（无 bes 或抛异常）时不记 `last_executed_date`，会在该小时内每 5s 重试。单台 bes 返回错误不会让 `reload_proxy_server` 抛异常，所以 `execute` 仍可能返回 True 并标记当日已执行。
- **04:00 调度的跨事件循环风险**：Web 组件线程执行 `CWebProxyApp.create_app()` 时创建 `http_client = tornado.httpclient.AsyncHTTPClient()`（注释写明“在当前事件循环中创建”；`CBaseWebApp.ThreadFunc` 由 `CThreadComponent.Start` 启动的线程执行）；`CDailyReloadTaskScheduler` 继承 `CThreadLoopComponent`，在独立线程的 `WorkFunc` 里用 `asyncio.run(...)` 调用 `reload_proxy_server`，复用的却是 Web 线程创建的那个 `http_client`。按 Tornado 的事件循环绑定语义，这里存在跨事件循环风险（可能超时或异常），未启动服务实测；更稳妥的做法是回到主循环调度或在线程内自建客户端。
- **多实例取舍**：逐 IP 上报能保证每个 center 都集齐，代价是每个 center 各触发一次扇出。当前代码栅栏状态只在进程内存，没有共享存储也没有选主；要避免重复扇出，需要外置状态或只让一个实例执行触发。

## 02：广播、状态聚合与 /metrics 聚合

### 演示的场景

- **① `/api/bes/status/quote` 广播**：`ProxyHub` 把 `/api/status/quote` 通过 GET 转发给 3 台 bes，聚合为 `{server_url: 响应}`；3 台行情水位一次看全，`broker-1` 停在 `2026-12-17` 一眼可见；广播本身不计入 `stats`。
- **② `/api/status` 聚合**：遍历已注册非 proxy 节点逐个查 `/api/status`，组装 `{server_url: {info: {server_type, cur_req_count, request_load_capacity, node_id}, detail: ...}}` 和顶层 `stats`；demo 中返回 3 bes + 1 cms，不含 bep 自身。脚本逐个打印 `info` 中的容量/身份与 `detail` 的 `data`；顶层 `stats` 只统计受限核心回测转发，demo 未模拟该类请求，保持 0（广播与状态查询本身不计入）。
- **③ `/metrics` 聚合**：抓取各 bes 的 `/metrics` 并加入 bep 自身指标，每条样本注入 `instance=<node_id>, server_type=...`；同名 metric 的 `# HELP` / `# TYPE` 跨实例去重（`up`、`request_count`、`request_failed_count`、`request_success_count`、`quote_symbol_count` 各 1 条，聚合文本共 29 行）；为每个目标合成 `up{instance,server_type} 0|1`；cms 虽也有 `/metrics`，但不在白名单，实例标签与样本都不出现在结果里。bep 自身 `request_count*{request="proxy_forward"}` 取受限核心回测转发计数（demo 未模拟，为 0），不用广播扇出次数代替。
- **④ 容器重建换 IP**：停掉 `bes-hq-1` 并模拟健康检查摘除旧 URL，在新端口用同一 `node_id` 启动替代实例并注册；重新抓 `/metrics` 显示 4 条 `up`（3 bes + 1 proxy）全为 1，`instance` 仍是 `quant_bes.node-hq-1:8081`，`quote_symbol_count` 样本变为 `5203.0`。脚本不实际运行重叠窗口，只在结论行说明：旧 URL 未摘除时旧目标贡献 `up=0`，与新的 `up=1` 形成同一 `instance` 的两条 `up`（重复 series，当前实现的已知边界）；若用 IP/URL 做 `instance`，重建会裂成两条 series。

**关键输出摘录**（端口每次随机，用 `PORT` 代替，`...` 表示省略重复行）：

```text
节点身份（node_id 固定）: [('backtest', 'quant_bes.node-hq-1:8081'), ('backtest', 'quant_bes.node-hq-2:8081'), ('backtest', 'quant_bes.node-broker-1:8081'), ('cache_update', 'quant_cms.node-hq-1:8070')]
ProxyHub（模拟 bep/be_center）监听 http://127.0.0.1:PORT，proxy 节点 quant_bep.node-hq-1:8080
成员边界: /api/status=bes+cms（非 proxy）；/api/bes/*=bes；/metrics=bes+proxy

① /api/bes/status/quote：向全部 bes 广播，一次拿到 3 台行情水位
GET http://127.0.0.1:PORT/api/bes/status/quote -> HTTP 200；data 共 3 台
  quant_bes.node-hq-1:8081         quote_max_date=2026-12-18 symbol_count=5200 is_loaded=True
  quant_bes.node-broker-1:8081     quote_max_date=2026-12-17 symbol_count=5192 is_loaded=True
  ...
  结论①: 一个入口看全 3 台水位，broker-1 落后一天；stats 保持 0（广播不计入）

② /api/status：聚合已注册非 proxy 节点（demo：3 bes + 1 cms）的 info + detail
GET http://127.0.0.1:PORT/api/status -> HTTP 200；data 共 4 个节点
  [backtest    ] quant_bes.node-hq-1:8081         cur=0/100 detail={'quote_max_date': '2026-12-18', 'symbol_count': 5200, 'is_loaded': True, 'load_days': 30}
  [cache_update] quant_cms.node-hq-1:8070         cur=0/100 detail={'service': 'cache_mgr_service', 'run_mode': 'src', 'task_status': {'daily_all': 'success'}}
  ...
  结论②: info 来自注册信息、detail 是节点响应；不含 proxy；stats 保持 0

③ /metrics：聚合 bes + bep（instance=node_id、HELP/TYPE 去重、合成 up）
GET http://127.0.0.1:PORT/metrics -> HTTP 200（29 行）
  HELP 各一次: ['up', 'request_count', 'request_failed_count', 'request_success_count', 'quote_symbol_count']
  TYPE 各一次: ['up', 'request_count', 'request_failed_count', 'request_success_count', 'quote_symbol_count']
  request_count{request="/api/quant/backtest/condition_choose_stock",instance="quant_bes.node-hq-1:8081",server_type="backtest"} 12.0
  request_count{request="proxy_forward",instance="quant_bep.node-hq-1:8080",server_type="proxy"} 0.0
  up{instance="quant_bes.node-hq-1:8081",server_type="backtest"} 1
  up{instance="quant_bep.node-hq-1:8080",server_type="proxy"} 1
  ...
  结论③: 同名 metric 的 HELP/TYPE 只留一份；instance 用 node_id；cms 不在白名单

④ 容器重建换 IP：停掉 bes-hq-1，在新端口用同一 node_id 启动替代实例
  重建: quant_bes.node-hq-1:8081 http://127.0.0.1:PORT -> http://127.0.0.1:PORT（node_id 不变）
  GET http://127.0.0.1:PORT/metrics -> HTTP 200，up 行：
    up{instance="quant_bes.node-hq-2:8081",server_type="backtest"} 1
    up{instance="quant_bes.node-broker-1:8081",server_type="backtest"} 1
    up{instance="quant_bes.node-hq-1:8081",server_type="backtest"} 1
    up{instance="quant_bep.node-hq-1:8080",server_type="proxy"} 1
  hq-1 样本: quote_symbol_count{instance="quant_bes.node-hq-1:8081",server_type="backtest"} 5203.0
  结论④: instance 用稳定 node_id 不变；重叠窗口旧目标 up=0 会导致重复 series
```

### 聚合规则（对应真实代码）

- **广播**：`BesBroadcastProxy` 同时支持 GET/POST `/api/bes/<path>`，转发到所有 `backtest` 节点的 `/api/<path>`，保留 query 与 body，只转发 `Content-Type` 请求头，单节点 timeout 10s；拒绝含 `://` 或 `..` 的 `sub_path`（400）。响应为 `{"status": 0, "msg": "success", "data": {server_url: 节点响应}, "stats": {...}}`。
- **状态聚合**：`BackendStatusProxy` 遍历 `get_all_server_list()`，对每个节点调 `query_status(date)`，默认 `request_timeout=3`；`date` 仅在匹配 `YYYY-MM-DD` 时透传，非法值静默忽略（置空），不返回 400。响应为 `{"status": 0, "msg": "success", "data": {...}, "stats": {...}}`，`stats` 在顶层，不在 `data` 内。
- **状态路由口径**：bes 的 `/api/status` 与 `/api/quote/status` 都是 `QuoteStatusHandler`（`data` + `stats`）；`/api/status/quote` 是 `QuoteDateStatusHandler`（只有 `status/msg/data`）。cms 的 `UnifiedStatusHandler` 挂在 `/api/status`、`/api/read_from_cache/status`、`/api/cache/status`。
- **指标聚合**：`MetricsHandle` 在 config_center 模式调 `aggregate_metrics_text()`，在 gateway 模式原样返回自身 `metrics_text()`；聚合目标来自 `METRICS_SERVER_TYPES = ("backtest", "proxy")`，并发 GET 每节点 `/metrics`（5s 超时）。
- **重标注**：`relabel_prometheus_text` 对每条样本注入 `instance`（取 `server.node_id`）与 `server_type`；样本已有 `{}` 时在内部追加，没有 `{}` 时补一个；`# HELP` / `# TYPE` 按 `(种类, metric 名)` 记入 `seen_meta` 跨实例去重，避免 Prometheus 报 second HELP line。
- **up 合成**：聚合端为每个目标生成 `up{instance="<node_id>",server_type="<type>"} 1|0`；目标被摘除后该系列直接消失，不会保留为 0。
- **稳定身份**：`get_node_id(port)` 取 `NODE_ID` 环境变量，缺省用 hostname，传端口时拼成 `base:port`；部署 compose 统一注入 `NODE_ID={{.Service.Name}}.{{.Node.Hostname}}`（global 模式下没有 `.Task.Slot`）。注册自报、发现同步透传、空值不覆盖（仅 truthy 时更新）三条路径都保住 `node_id`；`node_id` 为空时回退 server_url 的 IP。
- **Prometheus 侧**：`deploy/monitor/docker-compose/prometheus.yml` 对入口聚合任务配置 `honor_labels: true`，让聚合文本里注入的 `instance` / `server_type` 覆盖抓取目标自带的标签；抓取地址是入口域名 `/metrics`，不逐台直抓 `tasks.bes` / `tasks.bep`（直抓配置已注释）。
- **日志门面**：`/api/logs`、`/api/logs/nodes`、`/api/logs/node/list`、`/api/logs/node/file` 复用同一份注册表；`resolve_log_backend` 只允许已注册的非 proxy 节点，防止任意 URL 转发。`/api/logs` 页面本身不鉴权，`/api/logs/` 前缀的数据接口走 Basic 鉴权；本目录 demo 只演示状态与指标聚合，不单独演示日志转发。

### 状态与指标的口径和边界

- **`quote_max_date` 是各票最后一根 bar 日期的最大值，且排除 T0 盘中数据**：它只说明至少有一只票到该日期，不能证明全市场数据完整到位；`/health` 200 也不代表数据已加载，就绪判断要结合 `is_loaded`、`symbol_count` 与业务日期。
- **`/api/status` 是串行探测**：每个节点 `query_status` 默认 `request_timeout=3`（外层 `asyncio.wait_for` 为 6s），节点多、有节点卡死时最坏耗时约为 N × 3s；顶层 `stats` 只统计受限核心回测转发（`BacktestForwardProxy._record_count`）的计数，不含 `NoMetrics` 路由，也不含 `/api/status` 与 `/api/bes/*` 请求本身；demo 未模拟受限核心回测转发，顶层 `stats` 与 bep 自身 `request_count*` 保持 0。
- **`cur_req_count` 是网关进程本地的在途计数**：在 be_center 上通常恒为 0；多台 bep 各自独立，经 nginx 时看到的是被选中那台 bep 的本地视图。
- **cms 状态可能拖慢聚合**：下游 cms 的 `UnifiedStatusHandler` 在配置了 `cache_service_url` 且未关闭上游探测（`include_upstream`）时，会向上游 `/api/status` 探测（timeout 10s）。`BackendStatusProxy` 对单节点 `query_status` 默认 `request_timeout=3`，bep 的 3s 超时会先触发，把该 cms 记为失败（`detail` 为 `HTTP 504`）；cms 的 10s 上游探测在 bep 超时前来不及完成。
- **聚合成员边界不同**：
  - 经 nginx 的 `/api/status` → bep：`BackendStatusProxy` 遍历本地 `server_map`（拉取时跳过 `proxy`），含 `backtest` + `cache_update`（以及已注册的其他非 proxy 类型，如其他分支的 `actuator_cms`）；不含 bep 自身、be_center、`t0_ics`、`test_condition_service`。
  - 经 nginx 的 `/metrics` → be_center：只聚合 `backtest` + `proxy`，不含 cms / cms_syncer / 其他分支的 `actuator_cms` / `t0_ics` / `test_condition_service`。
  - 基线：本模块以 `dev_5.03`（HEAD `1f6e0d02`，2026-12-16，2026-12-21 查阅）为准，`ALLOWED_SERVER_TYPES = ("backtest", "cache_update", "proxy")` 只有三类；其他分支（`master` / `dev` / `inst_rank`，65e2baf8 起）另含 `actuator_cms`，仅用于状态 / 日志，不进转发池与 reload 栅栏。demo 只模拟 `backtest` 与 `cache_update`。
  - `t0_ics`、`test_condition_service` 不向 be_center 注册，不出现在 `query_server_list`、`/api/status`、`/metrics` 与 reload 扇出范围。
- **滚动更新重叠窗口的重复 series**：`aggregate_metrics_text` 不按 `node_id` 去重。start-first 更新时新旧任务同 `NODE_ID` 并存，旧 URL 不可达贡献 `up=0`、新 URL 贡献 `up=1`，同一 `instance` 出现两条 `up`，存在 Prometheus duplicate series 风险。这是按代码与部署配置推断的边界，未做 Swarm 实测；健康检查摘除旧 URL 后恢复单条。

## 为什么控制面放在入口代理（bep / be_center）

- **天然掌握全局名单**：所有 bes、cms 都向 be_center 注册，bep 也从 be_center 拉列表。栅栏、兜底、广播、聚合都需要“全部节点清单 + 统一触发”，放在入口层，业务服务之间无需互相知道地址。
- **外部只能到入口**：nginx 把 `/api` 与 `/config_center` 转到 bep / be_center，把 `/metrics` 转到 be_center；由入口扇出抓取再汇总，外部与 Prometheus 都只访问一个地址，不必把每个容器端口暴露出去。
- **业务代码保持在 bes handler 里**：bep / be_center 不执行行情计算，只做扇出、状态机、聚合与重试，所以同一份 `bin/be_proxy.py` 能以不同启动参数（带/不带 `-c`）分别承担 gateway 与 config_center 两个角色。
- **代价**：状态在每实例内存里，于是有 VIP 坑、重复扇出、重叠窗口重复 series；入口层成为单点控制面，安全边界（鉴权白名单、注册拦截）也必须专门处理。

## 对应真实项目：符号地图

表中路径均相对于 `quant.core.frame/`。

| 机制 | 真实文件 | 符号 | demo 对应 |
|---|---|---|---|
| cms 任务完成后上报 | `bin/cache_mgr_service.py` | `_make_submit_func`<br>`_report_reload_barrier` | 01 的 `report_barrier()` |
| 栅栏接收与判断 | `core/server/proxy.py` | `CReloadBarrier`<br>`CBackendServerManager.report_reload_done` | 01 的 `Center.report_reload_done()` |
| 触发增量更新 | `core/server/proxy.py` | `CBackendServerManager.reload_proxy_server`<br>`batch_operate_server` | 01 的 `Center.fanout_daily()` |
| 每日兜底 | `core/server/proxy.py`<br>`quant.public/nquant/qbase/common/biz_util.py` | `CDailyReloadTaskScheduler`<br>`CDailyTaskScheduler` | 01 的 `Center.fallback_full_reload()` |
| 稳定身份与域名解析 | `quant.public/nquant/qbase/common/util.py` | `get_node_id`<br>`resolve_with_socket` | 01/02 的 `node_id` 常量 |
| 广播 | `core/server/proxy.py` | `BesBroadcastProxy`<br>`batch_operate_server` | 02 的 `ProxyHub` `/api/bes/` |
| 状态聚合 | `core/server/proxy.py` | `BackendStatusProxy`<br>`CBackendServer.query_status`<br>`CBackendServer.to_info_dict` | 02 的 `ProxyHub` `/api/status` |
| 指标聚合与重标注 | `core/server/proxy.py` | `MetricsHandle`<br>`aggregate_metrics_text`<br>`relabel_prometheus_text` | 02 的 `/metrics` 与 `relabel_prometheus_text` |
| 指标白名单 | `core/server/proxy.py` | `CBackendServerManager.METRICS_SERVER_TYPES` | 02 的 `METRICS_SERVER_TYPES` |
| 日志门面（未单独演示） | `core/server/proxy.py` | `LogNodeListHandler`<br>`LogFileListProxy`<br>`LogFileProxy`<br>`resolve_log_backend` | 同一份注册表的转发与鉴权模式 |
| 部署注入身份与抓取配置 | `deploy/quant-center/docker-compose/dc-quant_inputs_src.yml`<br>`deploy/quant-downstream/docker-compose/dc-quant_service.yml`<br>`deploy/monitor/docker-compose/prometheus.yml` | `NODE_ID={{.Service.Name}}.{{.Node.Hostname}}`<br>`honor_labels: true` | 02 场景 ④ 与结论 |

## 注意事项

### 安全边界

- 控制面的 Basic 鉴权只覆盖 `AUTH_EXACT_PATHS` 的 8 个路径（`/api/register_server`、`/api/update_all_cache`、`/api/quote/reload`、`/api/operate_backtest`、`/api/push_index`、`/config_center/reload_barrier`、`/config_center/factory_cfg`、`/config_center/factory_cfg/field_list_update`）与 `/api/logs/` 前缀；`/api/logs` HTML 页面、`/api/status`、`/metrics`、`/api/server/query_server_list` 不在鉴权范围。本基线 `dev_5.03` 的 `AUTH_PREFIX_PATHS` 只有 `/api/logs/`；其他分支 `master` / `dev` 另增 `/api/actuator*` 路由与 `/api/actuator/` 鉴权前缀。
- **`/api/bes/*` 与 `/api/cache/*` 这两条通用转发路由未鉴权**：bes、cms 自身内部接口也没有鉴权。静态代码路径上，`POST /api/bes/quote/reload`、`POST /api/bes/quant_factor/config`、`POST /api/bes/push/parquet` 可以绕过对应受保护入口触达全部 bes；`POST /api/cache/update_all` 与受保护的 `/api/update_all_cache` 等效。这是已知安全风险（静态代码核对，未发送真实请求验证）；自研网关若要承担统一鉴权，需要按路由与方法做白名单，而不是只列几个精确路径。
- `core/biz_common/auth.py` 的账号表当前写死在代码里，属于安全隐患；这里只描述机制，不复述任何凭据。

### 文档漂移（事实校正）

- `ai_refs/proxy-ha.md` 写兜底为每天 03:00 且有 12h 冷却；当前代码是 `CDailyReloadTaskScheduler(task_hour=4)` 在 04:00 无条件执行，`execute` 里没有冷却判断。`ai_refs/upstream-downstream-chain.md` 写的 04:00 与代码一致。
- `CReloadBarrier` 的注释写“全量兜底由 bes 每日 04:00 自行执行”，实际由 be_center 的 `CDailyReloadTaskScheduler` 下发；bes 侧没有 04:00 自触发调度器。
- 上游文档/源码注释把栅栏或 04:00 兜底归到 bep/bes；实际由 config_center 角色的 be_center 执行/下发（`CDailyReloadTaskScheduler` 由 be_center 挂载）。
- `CReloadBarrier` 的 docstring 写 body 为 `{server_port, date}`；当前代码实际只使用 `date` 与 `node_id`，`node_id` 缺省回退请求源 IP。

### demo 与真实代码的差异、未实测项

- 真实服务是 Tornado 异步：`aggregate_metrics_text` 用 `asyncio.gather` 并发抓取，`CReloadBarrier` 异步 await 扇出；demo 用标准库 `urllib` 顺序调用，并把超时缩短为 01 的 10s、02 的 3s（状态探测）/ 5s（指标抓取）/ 10s（广播）；不内置校验清单或断言。
- 真实是 Docker Swarm 容器（global 多实例、overlay 网络、`tasks.` DNS 多 A 记录）；demo 用 `127.0.0.1` 临时端口 + 线程内 HTTP，VIP 的随机路由用固定顺序（cms-hq-1 → C1、cms-hq-2 → C2）模拟，保证输出可复现。
- 真实注册表由注册 HTTP 与心跳/健康检查线程维护；01 用 `Center.add()` 与直接 `registry.pop()` 改注册表模拟注册与摘除，02 用 `ProxyHub.register()` 与直接 `targets.pop()` 模拟注册与旧实例摘除。
- 真实 cms 没有 `/metrics` 路由，`/api/status/quote` 只由 bes 提供（广播只到 `backtest`）；demo 的 cms 也挂上这两个接口，用来直观验证 `/metrics` 聚合白名单与广播成员边界。
- 真实 `/health` 返回 `{"status": "healthy", "timestamp": ...}`（cms 另带 `service`）；02 的节点统一简化为 `{"status": 0, "msg": "healthy"}`。
- 真实 `BackendStatusProxy` 在单节点异常分支把错误写进 `results["quote"]`（疑似笔误）；demo 按节点 `server_url` 写入各自的 `detail`。
- 真实部署里 `/api/status` 经 nginx 到 bep、`/metrics` 经 nginx 到 be_center；demo 用一个 `ProxyHub` 兼任两者，proxy 自身指标直接取本机文本，而非 HTTP 抓取另一台 bep。
- 真实 04:00 调度由后台线程每 5s tick 触发；demo 直接调用 `Center.fallback_full_reload()`。
- 02 的 `ProxyHub` 只实现 GET `/api/bes/<sub>`，不演示 POST 转发、`sub_path` 校验与 `/api/status` 的 `date` 透传；场景 ④ 在抓 `/metrics` 前先摘除旧 URL（重叠窗口行为只在结论行说明）。01 只取上报 body 里的 `node_id`（不复现缺省回退请求源 IP），场景编号为 ①②③，cms 摘除作为 ① 补充单列一节；两个脚本的 `Center` / `ProxyHub` 均为顺序调用，不模拟并发上报竞争。
- 以下内容只做了静态代码/配置核对与推理，未在本机实测：Swarm 多 IP 解析与 VIP 路由、滚动更新重叠窗口的实际摘除时延、Prometheus `honor_labels: true` 的真实抓取行为、nginx 路由与超时。demo 里的日期、水位、计数均为构造值。

## 结论速记

- 栅栏 = “等全部存活数据节点完成，再统一通知计算节点”；状态在每个 be_center 进程内存，多实例必须逐 IP 上报（`tasks.be_center`），代价是每个 center 各触发一次扇出，bes 端靠互斥兜住重复。
- 04:00 兜底无条件执行，不看栅栏状态，用来修正增量更新覆盖不到的数据；每个 be_center 各跑各的定时器，多实例会多轮下发。
- 状态与指标聚合放在入口层：外部只认一个入口，由入口扇出抓取汇总；但成员边界不同——`/api/status` 看已注册的非 proxy 节点（`backtest` + `cache_update`；其他分支另含 `actuator_cms`），`/metrics` 只看 `backtest` + `proxy`；`t0_ics`、`test_condition_service` 不注册、不在聚合范围。
- 监控序列身份用稳定 `node_id`，不用 IP/URL；Prometheus 抓入口聚合 `/metrics` 并配 `honor_labels: true`；重叠窗口同 `node_id` 双目标会输出重复 `up`，是当前实现的已知边界。

## 相关链接

| 资源 | 内容 |
|---|---|
| [../README.md](../README.md) | 模块总览：由浅入深的学习路径、结论速览、术语表 |
| [../03_gateway/README.md](../03_gateway/README.md) | 上一阶段（L2 机制②）：按在途容量分流、故障转移与重试预算 |
| [../05_full_system/README.md](../05_full_system/README.md) | 下一阶段（L3 系统②）：mini 全系统串联 |
| [../00_design/20261221_02_需要bep吗_决策指南.md](../00_design/20261221_02_需要bep吗_决策指南.md) | 学完后复盘：什么时候需要 / 不需要 bep |
