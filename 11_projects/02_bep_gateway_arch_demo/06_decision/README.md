# 06_decision：判断要不要 bep

> 第 6 步（最后一步）：把前 4 步的机制变成一把判断尺子，回答「我的项目需不需要自研网关 / 注册中心 / 控制面」。

## 目录里的文件

| 文件 | 角色 | 作用 |
|---|---|---|
| [01_decision_helper.py](01_decision_helper.py) | **入口** | 参数解析、`--list` / `--scenario` / 全量输出编排 |
| [decision_scenarios.py](decision_scenarios.py) | **内部模块，不单独运行** | 规模 / 判定常量、结论文案、场景维度与 10 个内置场景 |
| [decision_rules.py](decision_rules.py) | **内部模块，不单独运行** | `evaluate(scenario)`：五问决策树规则求值 |
| [decision_advice.py](decision_advice.py) | **内部模块，不单独运行** | 按规模与命中维度生成推荐列表（`_recommended`）与原因（`_why`） |
| [decision_output.py](decision_output.py) | **内部模块，不单独运行** | 场景详情 / 速查表 / 未实测提示输出与 `resolve_scenario` 查找 |

## 运行

纯标准库，Python 3.11+。在仓库根目录执行：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"
"$PY" 11_projects/02_bep_gateway_arch_demo/06_decision/01_decision_helper.py        # 评估全部 10 个场景
"$PY" 11_projects/02_bep_gateway_arch_demo/06_decision/01_decision_helper.py --list  # 10 场景速查
"$PY" 11_projects/02_bep_gateway_arch_demo/06_decision/01_decision_helper.py --scenario 8
```

也可以进入本目录后直接 `"$PY" 01_decision_helper.py`；`--help` 查看参数。

## 五问判断

1. **有多个实例 / 多台机器吗？** 没有 → 单进程直接跑；单机多 worker 且无高级需求 → gunicorn / uvicorn，**不需要 bep**。
2. **节点清单会动态变化吗？** 不会 → nginx upstream / 云 LB / K8s Service；会 → 优先 K8s / Consul / Nacos / 云 LB，没有平台才考虑轻量注册中心。
3. **需要按业务语义做入口治理吗？** 按在途业务负载 / 容量选路、异构角色路由、只对 504 重试 + 预算 → 先评估 Envoy / Kong / APISIX，业务语义覆盖不了才自研轻量代理；不需要 → nginx / 云 LB。
4. **需要跨实例协调 / 统一视角吗？** 等全部节点就绪再 reload、全节点扇出、聚合状态 / metrics → 需要控制面，但可独立小服务或 MQ / 调度器 / 共享存储 / Prometheus，不一定要网关。
5. **只是 HTTPS / 静态 / 登录 / 普通限流吗？** 用 nginx / API 网关 / 中间件，不是 bep 的理由。

## 10 个内置场景速查

| # | 场景 | 判定 |
|---|---|---|
| 1 | 本地开发：单个 Flask 服务 | 不需要 |
| 2 | 单机生产：FastAPI 4 worker | 不需要 |
| 3 | 多机静态部署：Flask + nginx upstream | 不需要 |
| 4 | K8s 上多副本 FastAPI + Ingress | 不需要自研，用现成基础设施 |
| 5 | 普通业务 API：要 HTTPS / 登录 / 限流 | 不需要 |
| 6 | 多实例夜间统一刷新 + 聚合加载状态 | 需要控制面（不一定要网关） |
| 7 | 多机房 + 异构节点 + 业务负载 + 协调 | 需要自研轻量网关 / 注册中心 + 控制面 |
| 8 | quant.core.frame 现状 | 需要自研轻量网关 / 注册中心 + 控制面 |
| 9 | 单机 4 实例 + 滚动重启 + 健康检查 | 不需要 |
| 10 | 秒级把当日行情推给所有计算节点 | 需要控制面（不一定要网关） |

## 输出与规则

- 脚本输出分三段：逐场景评估（关键维度 / 判定 / 推荐 / 原因）、决策速查表、结论回顾。
- `evaluate(scenario)` 返回 dict，含 `needs_gateway`、`needs_registry`、`needs_control_plane`、`needs_standard_lb`、`registry_self_built`、`gateway_self_built`、`registry_mode`、`verdict`、`recommended`、`why`。
- 判定优先级：单进程 / 单机多 worker 无高级需求 → `不需要`；需要自研注册或网关 → `需要自研轻量网关/注册中心`（有控制面再加 `+ 控制面`）；平台已覆盖 → `用现成网关/服务发现，控制面另做` 或 `不需要自研，用现成基础设施`；只有控制面需求 → `需要控制面（不一定要网关）`。
- 内置 10 场景覆盖规则 1、2、3a、3d、4、5；规则 3b、3c 与 `platform_gateway=True` 可手工构造 dict 调用 `evaluate()`。

完整决策树、10 场景推荐与原因、自测题见 [决策指南](../00_design/20261221_02_需要bep吗_决策指南.md)；代码证据见 [架构拆解](../00_design/20261221_01_架构拆解与需求映射.md)。

下一步：[00_design 复盘（可选）→](../00_design/README.md) / [返回模块首页](../README.md)
