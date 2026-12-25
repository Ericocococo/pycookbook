"""asyncio —— 协程执行顺序与链式调用

标准库。Python 3.12。
运行: python coroutine_pipeline.py（也可由 01_coroutine.py 顺序调用）

演示：
  ④ asyncio.sleep：异步等待（不阻塞事件循环）
  ⑤ 协程链式调用
"""
import asyncio


def demo04_sleep_and_order():
    """④ asyncio.sleep 与执行顺序

    单独 await asyncio.sleep 没有并发效果（还是顺序执行）。
    要并发执行多个协程，需要 asyncio.gather 或 Task（见下一个文件）。
    """
    print("\n④ 顺序执行 vs 并发（预告）")

    async def task(name, delay):
        print(f"  [{name}] 开始")
        await asyncio.sleep(delay)
        print(f"  [{name}] 结束")

    async def sequential():
        """顺序执行：总耗时 = 各任务耗时之和"""
        t0 = asyncio.get_event_loop().time()
        await task("A", 0.2)
        await task("B", 0.2)
        elapsed = asyncio.get_event_loop().time() - t0
        print(f"  顺序执行总耗时: {elapsed:.2f}s（约 0.4s）")

    asyncio.run(sequential())


def demo05_chain():
    """⑤ 协程链式调用

    协程可以 await 其他协程，形成调用链。
    和普通函数调用一样，只是中间可能有 IO 等待。
    """
    print("\n⑤ 协程链式调用")

    async def fetch_data(url):
        print(f"  [fetch] 开始获取 {url}")
        await asyncio.sleep(0.1)    # 模拟网络请求
        return f"{url} 的数据"

    async def process_data(raw):
        print(f"  [process] 处理: {raw[:10]}...")
        await asyncio.sleep(0.05)   # 模拟处理
        return raw.upper()

    async def pipeline(url):
        raw = await fetch_data(url)     # 等 fetch 完
        result = await process_data(raw) # 等 process 完
        return result

    result = asyncio.run(pipeline("https://example.com"))
    print(f"  最终结果: {result}")


def main():
    """顺序运行本阶段全部 demo"""
    demo04_sleep_and_order()
    demo05_chain()


if __name__ == "__main__":
    main()
