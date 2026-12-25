"""06_decision 内部模块：规模 / 判定常量、结论文案、场景维度与 10 个内置场景。"""

SCALE_LABELS = {
    "single_process": "单进程单实例",
    "single_host_multi_worker": "单机多 worker",
    "multi_host_static": "多实例静态清单（单机多端口或多机）",
    "multi_host_dynamic": "多机动态成员",
    "multi_datacenter": "多机房",
}
SCALE_VALUES = tuple(SCALE_LABELS)

VERDICT_NO_NEED = "不需要"
VERDICT_SELF_BUILT = "需要自研轻量网关/注册中心"
VERDICT_SELF_BUILT_CONTROL = VERDICT_SELF_BUILT + " + 控制面"
VERDICT_READY_CONTROL_PLANE = "用现成网关/服务发现，控制面另做"
VERDICT_READY_INFRA = "不需要自研，用现成基础设施"
VERDICT_CONTROL_PLANE_ONLY = "需要控制面（不一定要网关）"

CONCLUSIONS = [
    "大多数 Flask/FastAPI 服务不需要自研 bep：单进程、单机多 worker、多机静态 upstream，"
    "以及平台已覆盖服务发现与入口的动态集群，用 gunicorn/uvicorn、nginx、K8s/云 LB 即可；"
    "HTTPS、静态文件、登录鉴权、普通限流也不是自研网关的理由。",
    "只有动态成员无平台发现，或需要按业务语义治理入口（在途负载/容量、异构角色路由、"
    "504 重试预算），或需要跨实例协调与统一视角（reload 栅栏、全节点推送、状态/metrics 聚合）"
    "时，才值得自研轻量网关/注册中心/控制面；quant.core.frame 属于这一类（场景 8）。",
    "需求要逐项拆开看：注册中心、通用转发、业务感知网关、控制面、监控聚合可分别由现成组件替代；"
    "平台已有的能力不要重复造，决定自研前先问“能不能用现成组件”。",
]

BOOL_FIELDS = (
    "dynamic_membership", "heterogeneous_roles", "business_aware_balancing",
    "custom_retry", "coordination", "aggregation",
    "platform_discovery", "platform_gateway", "tls_static_auth",
)


def _build_scenarios(specs: list[tuple[str, str, tuple[str, ...], str]]) -> list[dict]:
    """按 (name, scale, 为 True 的维度, note) 生成场景 dict 列表。"""
    scenarios = []
    for name, scale, flags, note in specs:
        scenario = {"name": name, "scale": scale}
        scenario.update(dict.fromkeys(BOOL_FIELDS, False))
        scenario.update(dict.fromkeys(flags, True))
        scenario["note"] = note
        scenarios.append(scenario)
    return scenarios


SCENARIOS: list[dict] = _build_scenarios([
    ("本地开发：单个 Flask 服务", "single_process", (),
     "单进程单实例：`flask run` / `uvicorn app:app`；不需要 nginx/bep/be_center。"),
    ("单机生产：FastAPI 4 worker", "single_host_multi_worker", (),
     "同机多 worker：`gunicorn -w 4` 或 `uvicorn --workers 4` 共享监听端口；不是 bep。"),
    ("多机静态部署：Flask + nginx upstream", "multi_host_static", (),
     "nginx `upstream` 写死 2~3 台后端，节点变更改配置并 reload；多机入口最小方案。"),
    ("K8s 上多副本 FastAPI + Ingress", "multi_host_dynamic",
     ("dynamic_membership", "platform_discovery", "platform_gateway"),
     "K8s EndpointSlice + readinessProbe 做发现，Ingress 做入口；平台已覆盖，不重复造。"),
    ("普通业务 API：要 HTTPS/登录/限流", "single_host_multi_worker", ("tls_static_auth",),
     "HTTPS/静态/登录/限流交给 nginx、API 网关或中间件；普通 RPS 限流≠按在途容量准入。"),
    ("多实例夜间统一刷新 + 聚合加载状态", "multi_host_static", ("coordination", "aggregation"),
     "reload 栅栏 + /api/status 聚合：等全部 cms 就绪再触发 bes，入口汇总各节点状态。"),
    ("多机房 + 异构节点 + 业务负载 + 协调", "multi_datacenter",
     ("dynamic_membership", "heterogeneous_roles", "business_aware_balancing",
      "custom_retry", "coordination", "aggregation", "tls_static_auth"),
     "假设场景：容器重建换 IP 使成员动态化；跨机房请求靠 GSLB/DNS，数据靠同步/拉取。"),
    ("quant.core.frame 现状", "multi_datacenter",
     ("dynamic_membership", "heterogeneous_roles", "business_aware_balancing",
      "custom_retry", "coordination", "aggregation", "tls_static_auth"),
     "Swarm 多节点 + be_center 逐 IP 注册 + 业务负载/重试预算 + reload 栅栏 + 状态聚合；"
     "已自建，评估维持/收敛。"),
    ("单机 4 实例 + 滚动重启 + 健康检查", "multi_host_static", (),
     "单机 4 实例滚动重启：优雅下线/就绪摘除 + nginx OSS 仅被动健康检查（max_fails）；"
     "主动探活用云 LB/Envoy/K8s；POST 非幂等慎自动重试。"),
    ("秒级把当日行情推给所有计算节点", "multi_host_static", ("coordination",),
     "T0 推送扇出（PushIndexHandler → 各 bes /api/push/parquet）；可用 MQ/发布订阅或工作流替代。"),
])
