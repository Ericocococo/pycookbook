# 02_registry：节点会变，就加注册中心

> 第 2 步：静态清单不够用时，引入「注册 + 心跳 + 拉列表 + 健康检查摘除」这一组机制。

## 学什么

- **推**：节点启动时向注册中心注册，之后周期发心跳续期。
- **拉**：网关周期从注册中心拉后端列表，缓存到本地；转发时只看本地缓存。
- **摘除**：节点心跳超时后，注册中心调 `GET /health` 探活，失败就从列表移除。
- **不在热路径**：单次业务请求不访问注册中心。

对应真实项目：`be_center`（`bin/be_proxy.py` 不带 `-c`，config_center mode）保存注册表；bep 周期拉取列表。

## 目录里的文件

| 文件 | 角色 | 作用 |
|---|---|---|
| [01_heartbeat_registry.py](01_heartbeat_registry.py) | **演示入口** | 参数解析 + 四个场景编排 + 事实校正 + 自动清理 |
| [registry_common.py](registry_common.py) | **内部模块，不单独运行** | 日志、HTTP 客户端、等待工具与线程内 HTTP 服务 |
| [registry_server.py](registry_server.py) | **内部模块，不单独运行** | `RegistryServer`：注册、心跳续期、列表查询与探活摘除 |
| [service_node.py](service_node.py) | **内部模块，不单独运行** | `ServiceNode`、`Registrar`：模拟 bes 节点与服务侧周期注册线程 |
| [discovery_consumer.py](discovery_consumer.py) | **内部模块，不单独运行** | `DiscoveryConsumer`：模拟 bep 周期拉列表、本地缓存与转发 |

## 运行

只用标准库，Python 3.11+；全程约 4 秒自动结束。在仓库根目录执行：

```bash
PY="/d/ProgramData/anaconda3/envs/quant311/python.exe"
"$PY" 11_projects/02_bep_gateway_arch_demo/02_registry/01_heartbeat_registry.py
```

也可以进入本目录后直接 `"$PY" 01_heartbeat_registry.py`；加 `--help` 看参数说明。

## 脚本里看什么

| 类 | 模拟谁 | 作用 |
|---|---|---|
| `RegistryServer` | be_center | 注册接口、拉列表接口、心跳超时后探活摘除 |
| `ServiceNode` | bes | 提供 `/health`、`/api/status`、`/api/compute` |
| `Registrar` | `CServerRegistExecuter` | 每 0.4 秒注册 / 续期一次心跳 |
| `DiscoveryConsumer` | bep | 每 0.3 秒拉列表到本地缓存，按缓存转发 |

四个场景：

1. A、B 两个节点注册，网关发现 2 个节点。
2. 停掉 B，心跳超时后 `/health` 失败，B 被摘除，网关列表只剩 A。
3. C 上线并注册，网关自动发现，不用改配置。
4. 停掉注册中心：demo 保留上次成功的列表（last-good）继续转发；**真实代码拉取失败会清空本地列表并返回 503**，这是标注过的教学改进。

**记住一句：** 只有「节点会动态变化 + 没有 K8s / Consul / Nacos 等平台服务发现」时，才需要自建轻量注册中心；有平台优先用平台。

## 对应真实代码

`core/server/proxy.py`：`CBackendServerManager.register_server`、`_health_check_servers`、`_update_servers_from_config_centers`、`QueryServerListHandler`；心跳注册器 `CServerRegistExecuter`（`quant.public/nquant/qbase/common/biz_util.py`）。

下一步：[03_gateway →](../03_gateway/README.md)
