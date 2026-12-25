# 04_control_plane：跨节点协调与统一视角

> 第 4 步：请求转发之外，还需要「等全部节点就绪再统一刷新」和「一个入口看全部状态 / 指标」。

## 学什么

- **reload 栅栏**：等全部存活的 `cache_update` 节点都上报 `daily_all` 完成，才向全部 `backtest` 节点发 `update_daily`；已触发或重复上报不重复下发。
- **04:00 兜底**：每天 04:00 无条件向全部 `backtest` 节点发全量 reload，修正增量更新覆盖不到的情况。
- **状态与指标聚合**：`/api/status` 聚合节点状态，`/api/bes/*` 广播到全部节点，`/metrics` 聚合 `backtest` + `proxy` 指标并带稳定 `node_id`。
- **稳定身份**：`node_id` 在容器重建换 IP 后保持不变，监控序列不断。

对应真实项目：`core/server/proxy.py` 的 `CReloadBarrier`、`CDailyReloadTaskScheduler`、`BackendStatusProxy`、`BesBroadcastProxy`、`aggregate_metrics_text`、`get_node_id`；以及 `bin/cache_mgr_service.py` 的 `_report_reload_barrier`。

## 目录里的文件

| 文件 | 角色 | 作用 |
|---|---|---|
| [01_reload_barrier.py](01_reload_barrier.py) | **演示入口** | reload 栅栏 + 多中心上报 + 04:00 兜底，编排 3 个场景并清理 |
| [02_broadcast_status_metrics.py](02_broadcast_status_metrics.py) | **演示入口** | 广播、状态聚合、`/metrics` 聚合与稳定 `node_id`，编排 4 个场景并清理 |
| [reload_common.py](reload_common.py) | **内部模块，不单独运行** | reload 栅栏 demo 的 HTTP 客户端、分节打印与线程内 HTTP 服务 |
| [reload_components.py](reload_components.py) | **内部模块，不单独运行** | `BesNode`、`Center`：模拟 bes 与 be_center 进程 |
| [metrics_common.py](metrics_common.py) | **内部模块，不单独运行** | 指标 demo 的 HTTP 客户端、Prometheus 重打标、分节打印与 HTTP 服务 |
| [metrics_nodes.py](metrics_nodes.py) | **内部模块，不单独运行** | `ServiceNode`：模拟 bes / cms 的健康、状态、指标接口 |
| [metrics_hub.py](metrics_hub.py) | **内部模块，不单独运行** | `ProxyHub`：广播、状态聚合与 `/metrics` 聚合 |

## 运行

只用标准库，Python 3.11+；两个脚本各约 0.4 秒。在仓库根目录执行：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"
"$PY" 11_projects/02_bep_gateway_arch_demo/04_control_plane/01_reload_barrier.py
"$PY" 11_projects/02_bep_gateway_arch_demo/04_control_plane/02_broadcast_status_metrics.py
```

两个脚本都支持 `--help` 查看参数说明；默认无参数运行，自动起本地模拟节点、打印结果并清理。

## 01_reload_barrier.py 看什么

| 场景 | 发生什么 | 结论 |
|---|---|---|
| ① 单中心 | 第一台 cms 上报 → 未集齐不触发；第二台上报 → 集齐触发一次；重复上报不再触发 | 等全部存活 cms 上报后才统一更新 bes |
| ② 多中心 | 走 VIP 随机分流 → 每台 center 各缺一台、永不触发；`tasks.` 逐 IP 上报 → 都能集齐但会重复扇出 | 栅栏状态在每个 center 进程内存里，不共享、无主从 |
| ③ 04:00 兜底 | 每个 center 各自执行一次全量 reload | 多实例会重复扇出，真实代码如此 |

## 02_broadcast_status_metrics.py 看什么

| 场景 | 看什么 | 结论 |
|---|---|---|
| ① 广播与状态 | `/api/status` 聚合本地节点状态；`/api/bes/*` 广播到全部 bes | 入口提供统一视角，业务详情在节点自己的 handler |
| ② metrics 聚合 | `/metrics` 只聚合 `backtest` + `proxy`，注入 `instance=node_id`、`server_type`，合成 `up`，HELP / TYPE 去重 | Prometheus 也可逐节点直抓；入口聚合是网络受限下的替代 |
| ③ 换 IP | 旧实例停掉、新端口注册同 `node_id` | 监控身份不会因为 IP 变化而断裂 |

**记住一句：** 多节点要「等齐再触发 / 广播 / 统一状态」就需要控制面，但**不一定要网关**——可以用调度器 + MQ + 共享存储 + Prometheus 等组合；bep / be_center 多实例是对等副本，没有主从，各自状态不共享。

下一步：[05_full_system →](../05_full_system/README.md)（可选综合） / [06_decision →](../06_decision/README.md)（判断要不要）
