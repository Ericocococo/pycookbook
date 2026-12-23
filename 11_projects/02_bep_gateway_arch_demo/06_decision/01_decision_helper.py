#!/usr/bin/env python3
"""bep 决策助手：什么时候需要自研网关/注册中心/控制面？

运行（在 06_decision/ 目录下；$PY 为任意 Python 3.11+ 可执行文件，本机 quant311 见 README）：
    "$PY" 01_decision_helper.py                     # 评估全部 10 个场景
    "$PY" 01_decision_helper.py --list              # 列出场景编号与名称
    "$PY" 01_decision_helper.py --scenario 7        # 只评估场景 7
    "$PY" 01_decision_helper.py --scenario "quant.core.frame 现状"

演示什么：
  把 01~05 学到的机制（注册中心、网关、控制面）变成可复用的“决策尺子”：按部署规模与
  需求维度判断是否需要自研 bep / be_center。判定输入是部署形态 + 需求维度，不是 Web 框架；
  注册中心、通用转发、业务感知网关、控制面、监控聚合拆开看，平台已覆盖时优先用现成。

注意：
  - 规则是经验阈值，不是硬性标准；平台已覆盖时不要重复造。
  - 规则实现与 00_design/20261221_02_需要bep吗_决策指南.md 一致，改规则要两边同步。
  - 单进程、单机多 worker（无任何高级需求时）、多机静态 upstream、TLS/静态/登录/限流
    都不是自研 bep 的理由。
  - 内置 10 个场景覆盖规则 1、2、3a、3d、4、5；规则 3b（只自研、无控制面）、
    3c（用现成网关/服务发现，控制面另做）与 platform_gateway=True 改变结论的情形未被内置场景覆盖，
    可手工构造场景 dict 调用 evaluate()。
  - 输出中的外部组件与配置为通用示例，未在本机实测；每次运行末尾会打印同样提示。
"""

import argparse
import sys


def force_utf8_stdio() -> None:
    """Windows 下 stdout 被重定向到管道/文件时默认用本地编码（如 GBK），统一改为 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass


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


def evaluate(scenario: dict) -> dict:
    """按决策指南 §2.3 五问树评估场景，返回需求判定、结论、推荐与原因。

    规则 1 单进程、规则 2 单机多 worker（无任何高级需求）直接不需要；
    规则 3a~3d 处理动态成员/入口治理，规则 4 仅协调/聚合，规则 5 其余标准负载均衡。
    """
    scale = scenario["scale"]
    if scale not in SCALE_VALUES:
        raise ValueError(f"未知 scale: {scale!r}，可选值: {SCALE_VALUES}")
    dynamic = bool(scenario["dynamic_membership"])
    hetero = bool(scenario["heterogeneous_roles"])
    biz_lb = bool(scenario["business_aware_balancing"])
    retry = bool(scenario["custom_retry"])
    coord = bool(scenario["coordination"])
    agg = bool(scenario["aggregation"])
    platform_disc = bool(scenario["platform_discovery"])
    platform_gw = bool(scenario["platform_gateway"])
    needs_gateway = hetero or biz_lb or retry or scale == "multi_datacenter"
    needs_registry = dynamic
    needs_control_plane = coord or agg
    needs_standard_lb = scale in ("multi_host_static", "multi_host_dynamic", "multi_datacenter")
    registry_self_built = dynamic and not platform_disc
    gateway_self_built = needs_gateway and not platform_gw
    advanced = needs_gateway or needs_registry or needs_control_plane

    if scale == "single_process" or (scale == "single_host_multi_worker" and not advanced):
        verdict = VERDICT_NO_NEED
    elif needs_registry or needs_gateway:
        if registry_self_built or gateway_self_built:
            verdict = VERDICT_SELF_BUILT_CONTROL if needs_control_plane else VERDICT_SELF_BUILT
        else:
            verdict = VERDICT_READY_CONTROL_PLANE if needs_control_plane else VERDICT_READY_INFRA
    elif needs_control_plane:
        verdict = VERDICT_CONTROL_PLANE_ONLY
    else:
        verdict = VERDICT_NO_NEED

    registry_mode = (
        "平台已覆盖，不需要自研" if dynamic and platform_disc
        else "无平台覆盖，需要引入或自研" if dynamic
        else "成员静态，不需要服务发现"
    )
    result: dict = {
        "name": scenario["name"],
        "scale": scale,
        "needs_gateway": needs_gateway,
        "needs_registry": needs_registry,
        "needs_control_plane": needs_control_plane,
        "needs_standard_lb": needs_standard_lb,
        "registry_self_built": registry_self_built,
        "gateway_self_built": gateway_self_built,
        "registry_mode": registry_mode,
        "verdict": verdict,
    }
    result["recommended"] = _recommended(scenario, result)
    result["why"] = _why(scenario, result)
    return result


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


def _short_reason(scenario: dict, result: dict) -> str:
    """为速查表生成简短的关键原因标签。"""
    labels = ["多机房"] if scenario["scale"] == "multi_datacenter" else []
    if scenario["dynamic_membership"]:
        labels.append("动态平台覆盖" if scenario["platform_discovery"] else "动态无平台")
    extra = {
        "heterogeneous_roles": "异构", "business_aware_balancing": "负载",
        "custom_retry": "504重试", "coordination": "协调",
        "aggregation": "聚合", "platform_gateway": "平台网关",
    }
    labels += [text for key, text in extra.items() if scenario[key]]
    if labels:
        return "/".join(labels)
    return {
        "single_process": "单进程单实例，无高级需求",
        "single_host_multi_worker": "同机多 worker，无高级需求",
    }.get(scenario["scale"], "多实例静态清单，标准 upstream 即可")


def print_scenario_detail(scenario: dict, result: dict, index: int) -> None:
    """打印单个场景的关键维度、判定、推荐与原因。"""
    print(f"场景 {index}：{scenario['name']}\n关键维度")
    pairs = [f"{key}={scenario[key]}" for key in ("scale", *BOOL_FIELDS)]
    for start in range(0, len(pairs), 3):
        print("  " + "  ".join(pairs[start : start + 3]))
    print(f"  note: {scenario['note']}\n判定：{result['verdict']}\n推荐：")
    print("\n".join(f"  {i}. {item}" for i, item in enumerate(result["recommended"], 1)))
    print("原因：\n" + "\n".join(f"  - {item}" for item in result["why"]))
    print()


def print_summary_table(results: list[tuple[dict, dict]]) -> None:
    """打印“# | 场景 | 判定 | 关键原因”速查表。"""
    print("# | 场景 | 判定 | 关键原因")
    for idx, (scenario, result) in enumerate(results, 1):
        reason = _short_reason(scenario, result)
        print(f"{idx} | {scenario['name']} | {result['verdict']} | {reason}")


UNVERIFIED_NOTICE = (
    "注：gunicorn/uvicorn/nginx/K8s/Consul/Nacos/Envoy/MQ 等外部组件与配置"
    "为通用示例，未在本机实测。"
)


def _print_unverified_footer() -> None:
    """在 --list、--scenario 与默认全量输出末尾提示外部组件与配置未在本机实测。"""
    print("\n" + UNVERIFIED_NOTICE)


def resolve_scenario(key: str) -> tuple[dict | None, str | None]:
    """按编号、完整中文名或唯一子串查找场景；失败时返回错误说明。"""
    text = key.strip()
    if text.isdigit():
        number = int(text)
        if 1 <= number <= len(SCENARIOS):
            return SCENARIOS[number - 1], None
        return None, f"编号 {number} 超出范围（1~{len(SCENARIOS)}）"
    matches = [scenario for scenario in SCENARIOS if text in scenario["name"]]
    if len(matches) == 1 or any(s["name"] == text for s in matches):
        return next((s for s in matches if s["name"] == text), matches[0]), None
    if matches:
        return None, f"子串 {text!r} 命中多个场景：" + "；".join(s["name"] for s in matches)
    return None, f"未找到场景 {text!r}，用 --list 查看可选场景"


def main(argv: list[str] | None = None) -> int:
    """命令行入口：默认全跑，--list 列场景，--scenario 只评估一个。"""
    force_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="bep 决策助手：按 10 个内置场景判断什么时候需要自研网关/注册中心/控制面",
        epilog=(
            "先设 PY（任意 Python 3.11+ 可执行文件，本机 quant311 见 README），再执行：\n"
            '  "$PY" 01_decision_helper.py [--list | --scenario NAME]'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--list", action="store_true", help="列出全部内置场景编号与名称")
    group.add_argument(
        "--scenario", metavar="NAME", help="只评估一个场景：编号、完整中文名或唯一子串"
    )
    args = parser.parse_args(argv)

    if args.list:
        print(f"内置场景（共 {len(SCENARIOS)} 个）：")
        for idx, s in enumerate(SCENARIOS, 1):
            print(f"  {idx:>2}. {s['name']}  [{s['scale']}：{SCALE_LABELS[s['scale']]}]")
        _print_unverified_footer()
        return 0

    if args.scenario is not None:
        scenario, error = resolve_scenario(args.scenario)
        if scenario is None:
            parser.error(error or "未找到场景")
        print("① 单场景评估\n")
        print_scenario_detail(scenario, evaluate(scenario), SCENARIOS.index(scenario) + 1)
        _print_unverified_footer()
        return 0

    results = [(scenario, evaluate(scenario)) for scenario in SCENARIOS]
    print("① 逐场景评估\n")
    for idx, (scenario, result) in enumerate(results, 1):
        print_scenario_detail(scenario, result, idx)
    print("② 决策速查表\n")
    print_summary_table(results)
    print("\n③ 结论回顾\n" + "\n".join(f"  {i}. {line}" for i, line in enumerate(CONCLUSIONS, 1)))
    _print_unverified_footer()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
