"""asyncio —— Task 并发基础：gather / create_task

标准库。Python 3.12。
运行: python gather_basics.py（也可由 02_task_gather.py 顺序调用）

直接 await 协程是顺序执行。
要并发执行多个协程，用 asyncio.gather 或 asyncio.create_task。

演示：
  ① asyncio.gather：并发等待多个协程
  ② asyncio.create_task：后台运行，不立即等待
  ③ gather vs 顺序：速度对比
"""
import asyncio


async def fetch(url, delay):
    """模拟网络请求"""
    await asyncio.sleep(delay)
    return f"{url} -> {delay}s"


def demo01_gather():
    """① asyncio.gather：并发等待多个协程

    gather(*coros) 同时启动所有协程，等全部完成后返回结果列表。
    总耗时 ≈ 最慢的那个，而不是所有耗时之和。
    结果顺序与传入顺序一致（不是完成顺序）。
    """
    print("① asyncio.gather 并发")

    async def main():
        t0 = asyncio.get_event_loop().time()
        results = await asyncio.gather(
            fetch("url_A", 0.3),
            fetch("url_B", 0.1),
            fetch("url_C", 0.2),
        )
        elapsed = asyncio.get_event_loop().time() - t0
        print(f"  结果（按传入顺序）: {results}")
        print(f"  总耗时: {elapsed:.2f}s（约 0.3s，不是 0.6s）")

    asyncio.run(main())


def demo02_create_task():
    """② asyncio.create_task：后台运行

    create_task(coro) 立即将协程包装成 Task 放入事件循环，
    无需 await 它就开始运行（与其他协程并发）。
    Task 有自己的生命周期，可以取消、查询状态。

    术语：
      Task   对协程的包装，是事件循环调度的基本单位
      done() / cancelled() / result() 查询 Task 状态
    """
    print("\n② create_task 后台任务")

    async def main():
        # 立即创建任务（开始运行），主协程继续做别的
        task_a = asyncio.create_task(fetch("A", 0.2), name="task_A")
        task_b = asyncio.create_task(fetch("B", 0.1), name="task_B")

        print(f"  任务已创建，A done={task_a.done()}, B done={task_b.done()}")

        # 主协程做点事
        await asyncio.sleep(0.05)
        print(f"  sleep 0.05 后，B done={task_b.done()}")

        # 等待任务完成并获取结果
        result_a = await task_a
        result_b = await task_b
        print(f"  结果 A: {result_a}")
        print(f"  结果 B: {result_b}")

    asyncio.run(main())


def demo03_gather_vs_sequential():
    """③ gather vs 顺序：速度对比"""
    print("\n③ 并发 vs 顺序速度对比")

    urls = [("url_1", 0.2), ("url_2", 0.2), ("url_3", 0.2), ("url_4", 0.2)]

    async def sequential():
        t0 = asyncio.get_event_loop().time()
        results = []
        for url, delay in urls:
            r = await fetch(url, delay)
            results.append(r)
        elapsed = asyncio.get_event_loop().time() - t0
        print(f"  顺序执行: {elapsed:.2f}s（约 0.8s）")

    async def concurrent():
        t0 = asyncio.get_event_loop().time()
        results = await asyncio.gather(*[fetch(url, delay) for url, delay in urls])
        elapsed = asyncio.get_event_loop().time() - t0
        print(f"  并发执行: {elapsed:.2f}s（约 0.2s）")

    asyncio.run(sequential())
    asyncio.run(concurrent())


def main():
    """顺序运行本阶段全部 demo"""
    demo01_gather()
    demo02_create_task()
    demo03_gather_vs_sequential()


if __name__ == "__main__":
    main()
