"""06_decision 内部模块：终端输出（场景详情、速查表、未实测提示）与场景查找。"""

from decision_scenarios import BOOL_FIELDS, SCENARIOS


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
