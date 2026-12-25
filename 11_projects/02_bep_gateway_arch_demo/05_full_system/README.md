# 05_full_system：可选综合演练

> 可选第 5 步：把前面四步装进一个 mini 系统，看它们怎么协同；不引入新概念，学完 01–04 再跑。

## 学什么

```text
StaticEntry（模拟 nginx）
   ├─ /config_center/*、/metrics ──► RegistryCenter（模拟 be_center）
   └─ 其余 /api* ──────────────────► Gateway（模拟 bep）──► BackendNode（bes / cms）
```

- **StaticEntry**：只做按路径的静态分流；`/api/register_server` 直接 403。
- **Gateway**：周期拉列表，轮询选 backtest 节点，保留 504 换节点重试；提供 `/api/status` 聚合、广播与自身 `/metrics`。
- **RegistryCenter**：维护注册表、心跳超时与 `/health` 摘除，提供 reload 栅栏、T0 推送扇出与 `/metrics` 聚合。
- **BackendNode**：bes 负责计算 / 状态 / 更新，cms 负责数据刷新上报；业务逻辑不在网关里。

## 运行

只用标准库，Python 3.11+；全程约 5 秒，跑完自动清理。在仓库根目录执行：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"

# 方式一：进入目录运行（推荐）
cd 11_projects/02_bep_gateway_arch_demo/05_full_system
"$PY" run_demo.py
"$PY" run_demo.py --help

# 方式二：在仓库根目录按脚本路径运行
"$PY" 11_projects/02_bep_gateway_arch_demo/05_full_system/run_demo.py
```

## 文件

| 文件 | 作用 |
|---|---|
| [common.py](common.py) | 标准库 HTTP 服务 / 客户端公共底座（JSON handler、`http()`、`wait_until`） |
| [system_utils.py](system_utils.py) | 内部模块，不单独运行：演示常量、响应包装、Prometheus 重打标、HTTP 启停与心跳 |
| [backend_node.py](backend_node.py) | 内部模块，不单独运行：`BackendNode`（bes 计算 / cms 数据刷新上报） |
| [registry_center.py](registry_center.py) | 内部模块，不单独运行：`RegistryCenter`（模拟 be_center：注册、摘除、栅栏、推送、metrics 聚合） |
| [gateway.py](gateway.py) | 内部模块，不单独运行：`Gateway`（模拟 bep：拉列表、转发重试、聚合广播、自注册） |
| [static_entry.py](static_entry.py) | 内部模块，不单独运行：`StaticEntry`（模拟 nginx 按路径静态分流） |
| [demo_context.py](demo_context.py) | 内部模块，不单独运行：`Demo` 演示上下文、场景常量与统一清理 |
| [scenarios.py](scenarios.py) | 内部模块，不单独运行：场景 ①–④（入口转发、状态聚合、metrics 聚合、节点掉线） |
| [scenarios_control.py](scenarios_control.py) | 内部模块，不单独运行：场景 ⑤–⑧（reload 栅栏、T0 推送扇出、新节点上线、停注册中心） |
| [run_demo.py](run_demo.py) | **入口**：8 个场景演示 + 16 项检查 + 自动清理 |

## 8 个场景看什么

| # | 场景 | 关键结果 |
|---|---|---|
| ① | 入口与转发 | 经 entry 转发给 gateway，再由 gateway 轮询到 3 台 bes；entry 对注册接口返回 403 |
| ② | 状态聚合与广播 | `/api/status` 聚合 5 个节点（3 bes + 2 cms，不含 bep）；`/api/bes/*` 广播到每台 bes |
| ③ | metrics 聚合 | 只聚合 backtest + proxy，注入 `instance=node_id` 与 `server_type`，cms 不出现 |
| ④ | 节点掉线 | 停掉 bes-2 后被 center 摘除并刷新，后续请求只落剩余节点 |
| ⑤ | reload 栅栏 | 两台 cms 都上报后触发一次 `update_daily`，重复上报不再触发 |
| ⑥ | T0 推送扇出 | cms 推给 center → 扇出到全部存活 bes；已下线节点不在范围 |
| ⑦ | 新节点上线 | 新 bes 启动并注册后被自动发现，开始接到流量 |
| ⑧ | 停注册中心 | gateway 保留 last-good 列表继续转发；新节点发现暂停 |

> 场景 ⑧ 是教学改进：**真实代码拉取失败时会清空本地后端列表并返回 503**；`be_center` 不在单次请求热路径，但 bep 每约 5 秒仍要拉列表。详见 [00_design/](../00_design/README.md)。

**记住一句：** bep 只做代理 / 治理，bes 做业务，be_center 做注册与控制面；真实代码见 `core/server/proxy.py`、`core/server/service.py`、`deploy/nginx/nginx.conf`，完整对照见 [00_design/](../00_design/20261221_01_架构拆解与需求映射.md)。

下一步：[06_decision →](../06_decision/README.md)
