# 03_gateway：怎么选节点、失败怎么退

> 第 3 步：已经有节点列表后，网关在每个请求上做三件事：**选谁、失败怎么退、怎么不放大故障。**

## 学什么

1. **按在途容量选节点**：每个后端有当前在途业务请求数 `calc_req_count` 和容量 `request_load_capacity`；达到容量视为 busy，跳过；全部 busy 立即返回 503（不排队）。
2. **按路径区分角色和负载**：核心回测路径计入负载；参数查询等路径不计数，但仍跳过 busy 节点；`/api/cache/*` 路由到 `cache_update` 节点。
3. **只对 504 换节点重试**：连接失败、请求超时、后端返回 504 都算 504；排除已试节点；`max_retries=3` 是**含首次的总尝试次数**（最多 3 次尝试）。
4. **重试预算（令牌桶）**：上限 100，每次重试扣 1，拿到最终响应回填 0.1；预算不足就不重试，防止后端故障时重试风暴压垮存活节点。
5. **不重试的情况**：业务错误 `HTTP 200 + status=-1`、后端 HTTP 500 等非 200 状态原样透传，不重试。

## 目录里的文件

| 文件 | 角色 | 作用 |
|---|---|---|
| [01_load_balance_busy_skip.py](01_load_balance_busy_skip.py) | **演示入口** | 轮询 + 容量感知 busy 跳过 + 全忙 503 + 角色路由，编排 4 个场景并清理 |
| [02_failover_retry_budget.py](02_failover_retry_budget.py) | **演示入口** | 只对 504 换节点重试 + 令牌桶预算，编排 4 个场景并清理 |
| [lb_common.py](lb_common.py) | **内部模块，不单独运行** | 负载均衡 demo 的 HTTP 基础设施、请求与并发工具 |
| [lb_components.py](lb_components.py) | **内部模块，不单独运行** | `BackendNode`、`MiniBep`：模拟后端节点与简化版网关 |
| [lb_scenarios.py](lb_scenarios.py) | **内部模块，不单独运行** | 负载均衡 demo 的 4 个场景函数（①–④） |
| [failover_common.py](failover_common.py) | **内部模块，不单独运行** | 故障转移 demo 的常量、单次转发与 HTTP 处理器 |
| [failover_components.py](failover_components.py) | **内部模块，不单独运行** | `BackendNode`、`ForwardResult`、`MiniBep`：可切换模式的节点与转发器 |
| [failover_scenarios.py](failover_scenarios.py) | **内部模块，不单独运行** | 故障转移 demo 的打印辅助与 4 个场景函数（①–④） |

## 运行

只用标准库，Python 3.11+；两个脚本各约 2 秒。在仓库根目录执行：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"
"$PY" 11_projects/02_bep_gateway_arch_demo/03_gateway/01_load_balance_busy_skip.py
"$PY" 11_projects/02_bep_gateway_arch_demo/03_gateway/02_failover_retry_budget.py
```

两个脚本都支持 `--help` 查看参数说明；默认无参数运行，自动起本地模拟节点、打印结果并清理。

## 两个脚本看什么

| 文件 | 演示场景 | 记住 |
|---|---|---|
| [01_load_balance_busy_skip.py](01_load_balance_busy_skip.py) | ① 轮询 ② 容量=1 时并发全忙返回 503 ③ 按角色路由到 cache_update ④ 计数路径 vs 不计数路径 | 在途业务容量不是 `least_conn`；选节点与占名额要原子 |
| [02_failover_retry_budget.py](02_failover_retry_budget.py) | ① slow / dead 节点 504 换节点重试 ② 业务错误与 HTTP 500 不重试 ③ 40 个请求耗尽令牌桶 ④ 恢复后逐次回补 | 只对 504 重试；令牌桶宁可让部分请求快速失败，也不放大重试流量 |

**记住一句：** 普通 nginx / 云 LB 只做连接级、请求级负载和基础重试；按业务在途容量选路和专用 504 重试预算，是标准组件不直接提供的业务逻辑，现成插件覆盖不了才自研。

## 对应真实代码

`core/server/proxy.py`：`BacktestForwardProxy._do_forward`、`BacktestForwardProxyNoMetrics`、`CBackendServer.check_server_is_busy`、`CBackendServer.proxy_request`、`CBackendServerManager.get_next_backtest_server`、`try_consume_retry_budget`、`refill_retry_budget`。

> 真实 bep 的令牌桶在 Tornado 单线程事件循环里访问，检查与扣减之间没有 `await`，所以不用加锁；本 demo 用线程模拟并发，因此加了 `threading.Lock`。多实例 bep 各自持有自己的计数与预算，不存在全局配额。

下一步：[04_control_plane →](../04_control_plane/README.md)
