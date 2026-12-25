# bep 网关架构学习 Demo —— 什么时候需要自己写网关？

> 从 `quant.core.frame` 的 `nginx → bep → bes` 出发，用 4 步核心 + 1 个决策工具看懂大多数服务不需要 bep、什么情况下才需要；另有 1 个可选综合练习。

- **bep** = backend proxy（业务代理网关）。与 **be_center** 同源（同一份 `bin/be_proxy.py`）：bep 带 `-c` 启动为 gateway mode（8080），be_center 不带 `-c` 启动为 config_center mode（8060）。
- **分析对象**：`quant.core.frame` 的 `dev_5.03` 分支（HEAD `1f6e0d02`，2026-12-16，2026-12-21 查阅；只读分析，未做运行态实测）。
- 所有 demo 只用 Python 标准库（Python 3.11+），每个脚本自动启动本地模拟节点、打印过程与结论、自动清理。

## 一张图看懂

```text
客户端 → nginx（TLS / 静态 / 固定路径分流）
           │
           ▼
         bep（业务代理网关：选节点、转发、重试）
           │
           ▼
         bes（业务后端：回测 / 计算）

bes / cms ──注册、心跳──► be_center（注册 / 控制面）
bep ──周期拉后端列表──► be_center
```

## 先看三句话

1. **框架不是判定输入**：Flask / FastAPI / Tornado / Sanic 不会因为用了某个框架就需要 bep；同规模、同需求下结论相同。
2. **大多数服务不需要 bep**：本地单进程、单机多 worker、多机静态 upstream、已有 K8s / 云 LB、只需要 HTTPS / 登录 / 普通限流，全部用现成设施。
3. **只有业务专属需求才值得自研**：节点动态变化且没有平台服务发现；按后端在途业务负载 / 容量选路；只对 504 换节点重试 + 重试预算；等全部节点完成再统一 reload。按「注册中心 / 通用转发 / 业务感知网关 / 控制面 / 监控聚合」拆开，只做缺失的那一块。

## 按顺序学（每一步只学一个概念）

| 步骤 | 看哪里 | 只学一件事 | 学完记住 |
|---|---|---|---|
| 1 | [01_no_bep/](01_no_bep/README.md) | 没有 bep 怎么跑：单进程、单机多 worker、多机静态 upstream | 这些情况都不需要 bep |
| 2 | [02_registry/](02_registry/README.md) | 节点会动态上下线：注册 + 心跳 + 拉列表 + 健康检查摘除 | 动态成员才需要注册中心；有 K8s / Consul / Nacos 优先用平台 |
| 3 | [03_gateway/](03_gateway/README.md) | 网关每次请求做什么：按在途容量选节点、busy 跳过、只对 504 重试 + 令牌桶 | 这是标准 LB 不直接提供的业务专属逻辑 |
| 4 | [04_control_plane/](04_control_plane/README.md) | 跨节点协调与统一视角：reload 栅栏、04:00 兜底、状态广播、`/metrics` 聚合、稳定 `node_id` | 需要控制面，但不一定要网关；bep / be_center 无主从，状态各进程独立 |
| 可选 5 | [05_full_system/](05_full_system/README.md) | 把 1–4 装进一个 mini 系统跑通 8 个场景 | 只是综合演练，不引入新概念 |
| 6 | [06_decision/](06_decision/README.md) | 用五问决策树 + 10 个场景判断「要不要 bep」 | **推荐顺序：1 → 2 → 3 → 4 → 6；5 可选** |

## 最短运行路径

在仓库根目录 `pycookbook/` 下执行（Git Bash）：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"

# 第 1 步：单进程服务需要开两个终端（终端 1 启动服务，Ctrl+C 停止；终端 2 运行客户端）
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/01_single_process.py
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/02_single_process_client.py

# 第 1 步补充：多进程 + 静态 upstream（自动运行、自动清理）
"$PY" 11_projects/02_bep_gateway_arch_demo/01_no_bep/03_static_upstream.py

# 第 2 步：注册中心
"$PY" 11_projects/02_bep_gateway_arch_demo/02_registry/01_heartbeat_registry.py

# 第 3 步：网关转发、选节点与重试
"$PY" 11_projects/02_bep_gateway_arch_demo/03_gateway/01_load_balance_busy_skip.py
"$PY" 11_projects/02_bep_gateway_arch_demo/03_gateway/02_failover_retry_budget.py

# 第 4 步：控制面
"$PY" 11_projects/02_bep_gateway_arch_demo/04_control_plane/01_reload_barrier.py
"$PY" 11_projects/02_bep_gateway_arch_demo/04_control_plane/02_broadcast_status_metrics.py

# 第 6 步：先看 10 个场景结论
"$PY" 11_projects/02_bep_gateway_arch_demo/06_decision/01_decision_helper.py --list

# 可选第 5 步：mini 全系统（在 05_full_system 目录内运行）
(cd 11_projects/02_bep_gateway_arch_demo/05_full_system && "$PY" run_demo.py)
```

- 除第 1 步服务端需要另开终端外，其余脚本都不需要参数，自动运行结束后清理；只监听 `127.0.0.1` 临时端口（服务端默认 8081，见 [01_no_bep/README.md](01_no_bep/README.md)）。
- 第 6 步的 `01_decision_helper.py` 不加参数会评估全部 10 个场景；`--scenario 8` 看 `quant.core.frame` 现状。

## 最小心智模型

| 术语 | 一句话 |
|---|---|
| **bep** | backend proxy：业务代理网关，负责转发、按业务负载选路、重试与控制面接口；真实项目用 Tornado 实现 |
| **be_center** | 注册 / 配置中心：维护后端列表、reload 栅栏、推送扇出、`/metrics` 聚合；不在单次请求热路径上 |
| **bes / cms** | 真实干活的节点：bes 回测 / 计算，cms 夜间数据刷新 |
| **nginx** | 入口层：TLS、静态文件、固定路径分流、超时 / 缓冲 |
| **reload 栅栏** | 等全部存活的 cms 完成 `daily_all` 后，统一通知全部 bes 做增量更新 |
| **重试预算** | 令牌桶：上限 100，每次重试扣 1，正常响应回填 0.1，防止故障时重试放大 |

## 需要深入时再看（可选）

- [00_design/](00_design/README.md)：决策指南 + 架构拆解与需求映射（代码证据、文档漂移、避坑）；学完 01–06 后复盘用。
- [06_decision/README.md](06_decision/README.md)：决策工具的输出字段、规则与自测方法。
- 每个阶段目录的 `README.md`：该阶段脚本的说明、输出要点与对应真实代码。

## 注意事项

- 本模块文档与 demo 不包含任何凭据；真实项目 `core/biz_common/auth.py` 的账号写死在代码里，Basic 鉴权只覆盖部分路径，自研网关不要把现有实现当完整安全组件（详见 [00_design/](00_design/README.md)）。
- 文档里的 gunicorn / uvicorn / nginx / K8s / Consul / Nacos / Envoy / MQ / Prometheus 等外部组件仅为通用替代思路，**未在本机实测**；本机 quant311 未安装 Flask / FastAPI / Sanic / gunicorn / uvicorn / waitress / nginx。
- `05_full_system` 保留 last-good 后端列表是教学改进；真实代码拉取失败会清空列表并返回 503（详见 [00_design/](00_design/README.md)）。

同系列：[01_ntrade_arch_demo](../01_ntrade_arch_demo/README.md)
