"""03_gateway 故障转移 demo 内部模块：打印辅助与四个演示场景。"""

from failover_common import BUDGET_MAX, MAX_RETRIES, PATH
from failover_components import BackendNode, ForwardResult, MiniBep


def print_result(tag: str, r: ForwardResult) -> None:
    info = " ".join(f"{k}={v}" for k, v in r.payload.items())
    print(f"  {tag}: {' → '.join(r.trace)} | HTTP {r.status} {info} | attempts={r.attempts} "
          f"retries={r.attempts - 1} tried={r.tried} need_health_check={r.need_check} "
          f"budget={r.budget:.2f}")


def retries_without_budget(ok: list[bool], requests: int, max_retries: int) -> tuple[int, int]:
    """按同样轮询+exclude+max_attempts 推演无令牌桶时的 (总重试次数, 成功数)。"""
    total = len(ok)
    max_attempts = max(1, min(max_retries, total))
    offset = retries = success = 0
    for _ in range(requests):
        tried: set[int] = set()
        for attempt in range(max_attempts):
            while (index := offset % total) in tried:
                offset += 1
            offset += 1
            tried.add(index)
            if ok[index]:
                success += 1
                break
            retries += attempt + 1 < max_attempts  # 非最后一次尝试失败算一次重试
    return retries, success


def demo_failover(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ① 故障转移：慢节点超时 / 节点断连 → 504 → 换节点重试 =====")
    nodes["B2"].mode = "slow"
    bep.offset = 1  # 指针指向 B2
    print_result("A. slow 1.0s>0.3s", bep.forward("POST", PATH))
    nodes["B2"].mode = "dead"
    bep.offset = 1
    print_result("B. dead 直接断连", bep.forward("POST", PATH))
    bep.offset = 1
    skipped = bep.pick(exclude={nodes["B2"].url}).name
    print(f"  C. exclude 生效：指针指向 B2 时排除 B2 → pick={skipped}")
    print("  结论：slow/dead 都映射 504 并换节点重试；dead 节点仍在注册表里，摘除靠健康检查。")


def demo_no_retry(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ② 业务错误与后端 HTTP 500：原样透传，不重试 =====")
    nodes["B1"].mode = "biz_error"
    bep.offset = 0
    print_result("biz_error", bep.forward("POST", PATH))
    nodes["B1"].mode = "http_500"
    bep.offset = 0
    print_result("http_500", bep.forward("POST", PATH))
    print("  结论：重试只看 status_code == 504；200+status=-1 与 500 都 attempts=1。")


def demo_retry_storm(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ③ 重试风暴：B2/B3 宕机、B1 正常，连续 40 个请求 =====")
    nodes["B1"].mode = "ok"
    nodes["B2"].mode = nodes["B3"].mode = "dead"
    bep.offset = 0
    bep.retry_budget = BUDGET_MAX
    results = [bep.forward("POST", PATH) for _ in range(40)]
    success = sum(r.status == 200 for r in results)
    final_504 = sum(r.status == 504 for r in results)
    total_retries = sum(r.attempts - 1 for r in results)
    no_retries, no_success = retries_without_budget([True, False, False], 40, MAX_RETRIES)
    first_504 = next(i for i, r in enumerate(results, 1) if r.status == 504)
    for index in (1, 2, first_504, 40):
        print_result(f"请求 #{index:02d}", results[index - 1])
    print(f"  汇总（40 个请求）：200 × {success}，504 × {final_504}，总重试={total_retries}，"
          f"预算 {BUDGET_MAX:.2f} → {bep.retry_budget:.2f}")
    print(f"  无预算对照（同轮询+exclude 推演）：总重试={no_retries}，{no_success} 个 200")
    print("  结论：令牌桶把重试从 78 次压到 23 次，代价是部分请求快速 504；响应仍回填 0.1。")


def demo_recovery(nodes: dict[str, BackendNode], bep: MiniBep) -> None:
    print("\n===== ④ 恢复回补：B2/B3 恢复，20 个成功请求把预算补回来 =====")
    nodes["B2"].mode = nodes["B3"].mode = "ok"
    budget_before = bep.retry_budget
    statuses = [bep.forward("POST", PATH).status for _ in range(20)]
    print(f"  20 个请求：HTTP 200 × {statuses.count(200)}；预算 {budget_before:.2f} → "
          f"{bep.retry_budget:.2f}（+{bep.retry_budget - budget_before:.2f}，每次响应 +0.1）")
    print("  结论：预算渐进回补，约 10 次成功才补回 1 个可重试令牌，避免抖动期立刻回到风暴。")
