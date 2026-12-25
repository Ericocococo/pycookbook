"""itertools 无穷迭代器实战 —— ID 生成器与轮询调度

Python 3.12。
运行: python infinite_scenarios.py（也可由 01_infinite.py 顺序调用）

演示：
  ⑤ 实际场景：带序号的无穷 ID 生成器
  ⑥ 实际场景：轮询调度（Round-Robin）
"""

import itertools


# ---------------------------------------------------------------------------
# ⑤ 实际场景：唯一 ID 生成器
# ---------------------------------------------------------------------------

def make_id_generator(prefix: str = ""):
    """生成带前缀的唯一自增 ID"""
    for n in itertools.count(1):
        yield f"{prefix}{n:06d}"


def demo05_id_generator():
    """⑤ 实际场景：无穷 ID 生成器"""
    print("\n⑤ 唯一 ID 生成器")

    order_id = make_id_generator("ORD-")
    user_id = make_id_generator("USR-")

    for _ in range(3):
        print(f"  {next(order_id)}  {next(user_id)}")


# ---------------------------------------------------------------------------
# ⑥ 实际场景：轮询调度
# ---------------------------------------------------------------------------

def round_robin(workers: list):
    """轮询调度：任务均匀分配给各 worker"""
    worker_cycle = itertools.cycle(workers)

    def assign(task: str) -> str:
        worker = next(worker_cycle)
        return f"任务 {task!r} → {worker}"

    return assign


def demo06_round_robin():
    """⑥ 实际场景：轮询调度"""
    print("\n⑥ 轮询调度")

    assign = round_robin(["Worker-1", "Worker-2", "Worker-3"])
    tasks = ["查询A", "写入B", "更新C", "删除D", "查询E", "写入F"]

    for task in tasks:
        print(f"  {assign(task)}")


def main():
    """顺序运行本阶段全部 demo"""
    demo05_id_generator()
    demo06_round_robin()


if __name__ == "__main__":
    main()
