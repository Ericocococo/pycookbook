"""asyncio —— Task 并发进阶：异常处理、wait 与 TaskGroup

标准库。Python 3.12。
运行: python gather_advanced.py（也可由 02_task_gather.py 顺序调用）

复用 gather_basics.py 中的模拟请求函数 fetch。

演示：
  ④ 异常处理：gather 的 return_exceptions
  ⑤ asyncio.wait：更精细的控制（超时 / 任意完成）
  ⑥ TaskGroup（Python 3.11+）：结构化并发
"""
import asyncio

from gather_basics import fetch


def demo04_gather_exceptions():
    """④ gather 异常处理

    默认情况下，任意一个协程抛异常，gather 立即抛出该异常（其他任务继续运行但结果被丢弃）。
    return_exceptions=True：把异常当作正常结果返回，不中断其他任务。
    """
    print("\n④ gather 异常处理")

    async def bad_fetch(url, delay, fail=False):
        await asyncio.sleep(delay)
        if fail:
            raise ValueError(f"{url} 请求失败")
        return f"{url} 成功"

    async def main():
        # return_exceptions=True：异常作为结果返回，不中断
        results = await asyncio.gather(
            bad_fetch("A", 0.1),
            bad_fetch("B", 0.1, fail=True),
            bad_fetch("C", 0.1),
            return_exceptions=True,
        )
        for r in results:
            if isinstance(r, Exception):
                print(f"  失败: {r}")
            else:
                print(f"  成功: {r}")

    asyncio.run(main())


def demo05_wait():
    """⑤ asyncio.wait：更精细的控制

    wait(tasks, timeout, return_when) 返回 (done_set, pending_set)。
    return_when 可选：
      ALL_COMPLETED  （默认）全部完成
      FIRST_COMPLETED 任意一个完成就返回
      FIRST_EXCEPTION 任意一个抛异常就返回
    """
    print("\n⑤ asyncio.wait")

    async def main():
        tasks = [
            asyncio.create_task(fetch("fast", 0.1)),
            asyncio.create_task(fetch("slow", 0.4)),
            asyncio.create_task(fetch("mid", 0.2)),
        ]

        # 等待第一个完成即返回
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        print(f"  第一个完成: {[t.result() for t in done]}")
        print(f"  仍在运行: {len(pending)} 个")

        # 取消剩余任务
        for t in pending:
            t.cancel()
        await asyncio.gather(*pending, return_exceptions=True)

    asyncio.run(main())


def demo06_task_group():
    """⑥ TaskGroup（Python 3.11+）：结构化并发

    TaskGroup 保证所有任务在 with 块结束时都完成（或被取消）。
    任意一个任务抛异常，组内其他任务自动取消，异常向外传播。
    比 gather 更安全：不会留下"游离的 Task"。
    """
    print("\n⑥ TaskGroup（Python 3.11+）")

    async def main():
        results = []
        async with asyncio.TaskGroup() as tg:
            t1 = tg.create_task(fetch("A", 0.2))
            t2 = tg.create_task(fetch("B", 0.1))
            t3 = tg.create_task(fetch("C", 0.15))
        # with 块结束时，所有任务已完成
        results = [t1.result(), t2.result(), t3.result()]
        print(f"  结果: {results}")

    asyncio.run(main())


def main():
    """顺序运行本阶段全部 demo"""
    demo04_gather_exceptions()
    demo05_wait()
    demo06_task_group()


if __name__ == "__main__":
    main()
