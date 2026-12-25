"""06_decision 内部模块：五问决策树规则求值（evaluate）。"""

from decision_advice import _recommended, _why
from decision_scenarios import (
    SCALE_VALUES,
    VERDICT_CONTROL_PLANE_ONLY,
    VERDICT_NO_NEED,
    VERDICT_READY_CONTROL_PLANE,
    VERDICT_READY_INFRA,
    VERDICT_SELF_BUILT,
    VERDICT_SELF_BUILT_CONTROL,
)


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
