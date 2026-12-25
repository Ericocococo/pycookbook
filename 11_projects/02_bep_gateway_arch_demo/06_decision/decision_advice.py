"""06_decision 内部模块：按规模与命中维度生成推荐列表与原因列表。"""


def _recommended(scenario: dict, result: dict) -> list[str]:
    """按规模、平台覆盖与命中维度组合 2~4 条简短建议。"""
    scale = scenario["scale"]
    dynamic = scenario["dynamic_membership"]
    platform_disc = scenario["platform_discovery"]
    platform_gw = scenario["platform_gateway"]

    base = {
        "single_process": "单进程直接运行：Flask `flask run`，FastAPI `uvicorn app:app`",
        "single_host_multi_worker": "同机多 worker：`gunicorn -w 4` / `uvicorn --workers 4`",
        "multi_host_static": "多实例静态入口：nginx `upstream` / 云 LB / K8s Service",
        "multi_host_dynamic": (
            "服务发现与入口交给平台（K8s Endpoints + Ingress/云 LB），不重复造"
            if platform_disc
            else "无平台发现：优先 Consul/Nacos/云 LB 后端组；"
            "自研做推注册 + 心跳 + 拉列表 + 健康摘除"
        ),
        "multi_datacenter": (
            "多机房入口靠 GSLB/DNS/云 LB；动态成员优先 Consul/Nacos，自研 tasks.<service> 逐 IP；"
            "跨机房数据走同步/拉取/对象存储；TLS/静态/登录/限流交给 nginx/API 网关"
        ),
    }
    recs = [base[scale]]

    if dynamic and scale not in ("multi_host_dynamic", "multi_datacenter"):
        recs.append(
            "动态成员已由平台服务发现覆盖，不重复造注册中心" if platform_disc
            else "动态成员无平台发现：优先 Consul/Nacos/云 LB；"
            "自研做推注册 + 心跳 + 拉列表 + 健康摘除"
        )

    if result["needs_gateway"]:
        parts = [
            label for flag, label in (
                ("heterogeneous_roles", "异构按 server_type/路径分流"),
                ("business_aware_balancing", "按在途业务容量选节点，满载跳过/503"),
                ("custom_retry", "只对 504 换节点重试 + 令牌桶预算，业务错误 200+status=-1 不重试"),
            ) if scenario[flag]
        ]
        if scale == "multi_datacenter":
            parts.append("多机房入口治理")
        prefix = (
            "已有 API 网关/Service Mesh，通用转发用现成能力，业务语义再评估扩展："
            if platform_gw
            else "无现成网关，先评估 Envoy/Kong/APISIX/OpenResty，业务语义强再自研轻量代理："
        )
        recs.append(prefix + "；".join(parts))

    if result["needs_control_plane"]:
        coord, agg = scenario["coordination"], scenario["aggregation"]
        if coord and agg:
            recs.append(
                "控制面（可独立小服务，不一定要网关）：成员清单 + 栅栏触发或全节点推送，"
                "聚合 /api/status、/metrics；可用 MQ/发布订阅、共享 ready marker、"
                "工作流（Airflow/Argo）、Prometheus + Grafana；自研注意 tasks.<service> 逐 IP、"
                "稳定 node_id、定时兜底"
            )
        elif coord:
            recs.append(
                "跨实例统一触发/扇出：等齐就绪再触发（栅栏）或广播；可用 MQ/发布订阅、"
                "共享存储 ready marker、工作流（Airflow/Argo）替代"
            )
        elif agg:
            recs.append("状态/metrics/日志聚合放在入口或独立服务，Prometheus 逐目标抓取亦可")

    if scenario["tls_static_auth"] and scale != "multi_datacenter":
        recs.append("HTTPS/静态/登录/普通限流交给 nginx/API 网关/中间件，不是自研 bep 的理由")

    if not (
        result["needs_gateway"] or result["needs_control_plane"] or result["registry_self_built"]
    ):
        if dynamic and platform_disc:
            recs.append("平台已覆盖发现与入口：不需要自研 bep/be_center，有业务语义/协调需求再评估")
        elif not scenario["tls_static_auth"] and not dynamic:
            recs.append("未命中任何高级需求：标准方案已足够，不需要额外的 bep/be_center")

    return recs[:4]


def _why(scenario: dict, result: dict) -> list[str]:
    """按规模与命中维度生成 2~4 条简短原因，引用命中的字段名。"""
    scale = scenario["scale"]
    scale_reasons = {
        "single_process": "scale=single_process：单进程单实例，无多节点治理需求",
        "single_host_multi_worker": "scale=single_host_multi_worker：同机多 worker 共享端口",
        "multi_host_static": "scale=multi_host_static：多实例静态清单（单机多端口或多机）",
        "multi_host_dynamic": "scale=multi_host_dynamic：多机动态成员换 IP，需标准 LB 与服务发现",
        "multi_datacenter": "scale=multi_datacenter：多机房入口需 GSLB/DNS/云 LB，数据需同步/拉取",
    }
    why = [scale_reasons[scale]]

    if scenario["dynamic_membership"]:
        disc = scenario["platform_discovery"]
        state = "已覆盖，不用自研注册中心" if disc else "无平台覆盖，需服务发现（优先现成）"
        why.append(f"dynamic_membership=True，platform_discovery={disc}：{state}")

    if result["needs_gateway"]:
        hits = [
            label for flag, label in (
                ("heterogeneous_roles", "heterogeneous_roles=True（异构/路径路由）"),
                ("business_aware_balancing", "business_aware_balancing=True（在途负载/容量）"),
                ("custom_retry", "custom_retry=True（504 换节点重试 + 预算）"),
            ) if scenario[flag]
        ]
        if scale == "multi_datacenter":
            hits.append("scale=multi_datacenter（多机房入口）")
        pg = scenario["platform_gateway"]
        gw = "已有现成设施" if pg else "业务语义无现成设施"
        why.append(f"入口治理命中：{'；'.join(hits)}；platform_gateway={pg}（{gw}）")

    if result["needs_control_plane"]:
        hits = []
        if scenario["coordination"]:
            hits.append("coordination=True（等齐就绪统一触发/广播）")
        if scenario["aggregation"]:
            hits.append("aggregation=True（聚合状态/metrics/日志）")
        why.append("跨实例视角命中：" + "；".join(hits) + "，需要控制面")

    if scenario["tls_static_auth"]:
        tls_reason = "tls_static_auth=True：HTTPS/静态/登录/限流不是自研 bep 的理由"
        if len(why) < 4 and scale != "multi_datacenter":
            why.append(tls_reason)
        else:
            why[0 if scale == "multi_datacenter" else -1] += "；另外，" + tls_reason

    if len(why) < 2:
        why.append("动态成员、异构、业务负载、重试、协调、聚合均未命中，标准基础设施即可满足")
    return why[:4]
