"""asyncio 暂停机制 —— yield / await / async yield 对比

Python 3.12。
运行: python asyncio_yield_await.py
（由 02_advanced.py 按顺序调用；也可单独运行）

演示：
  ④ yield / await / async yield：三种暂停机制对比
"""
import asyncio


# ---------------------------------------------------------------------------
# ④ yield / await / async yield 对比
# ---------------------------------------------------------------------------

def demo04_yield_await():
    """④ 三种暂停机制：yield 逐个产出 / await 异步等待 / async yield 两者结合"""
    print("\n④ yield / await / async yield 对比")

    # ── yield：同步生成器，逐个产出 ──
    def count_up(n: int):
        """普通生成器，每次 next() 跑到下一个 yield 暂停"""
        for i in range(n):
            print(f"    yield 产出 {i}")
            yield i

    print("  yield 演示:")
    for x in count_up(2):
        print(f"    拿到: {x}")

    # ── await：异步等待 IO ──
    async def fetch(msg: str):
        """await 暂停自己，等 IO 完成再继续"""
        print(f"    await 开始 {msg}")
        await asyncio.sleep(0.05)          # 模拟异步 IO
        print(f"    await 完成 {msg}")
        return msg.upper()

    async def await_demo():
        print("  await 演示:")
        result = await fetch("hello")      # 暂停，等 fetch 跑完
        print(f"    拿到: {result}")

    asyncio.run(await_demo())

    # ── async yield：先异步等，再产出 ──
    async def stream():
        """异步生成器：每次迭代先 await 等 IO，再 yield 产出"""
        for msg in ["A", "B"]:
            data = await fetch(msg)        # 先异步等 IO
            yield data                     # 再产出给调用方

    async def async_yield_demo():
        print("  async yield 演示:")
        async for item in stream():        # async for 逐次取值
            print(f"    拿到: {item}")

    asyncio.run(async_yield_demo())

    print()
    print(f"  关键区别:")
    print(f"    yield  → 同步逐个产出，不涉及 IO 等待")
    print(f"    await  → 异步等 IO，拿到结果后继续")
    print(f"    async yield → 每产出一个之前先 await 等 IO")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_yield_await()


if __name__ == "__main__":
    main()
