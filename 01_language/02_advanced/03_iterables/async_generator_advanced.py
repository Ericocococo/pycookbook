"""异步生成器 —— 进阶：aclose 清理、模拟异步分页拉取

Python 3.12。运行: python async_generator_advanced.py
入口 05_async_generator.py 按原顺序调用本模块 main()。

演示：
  ④ aclose() 与 finally 清理
  ⑤ 实际场景：模拟异步分页拉取
"""

import asyncio


# ---------------------------------------------------------------------------
# ④ aclose() 与 finally 清理
# ---------------------------------------------------------------------------

async def resource_gen():
    """模拟持有资源的异步生成器"""
    print("  [gen] 资源打开")
    try:
        for i in range(100):
            await asyncio.sleep(0)
            yield i
    except GeneratorExit:
        # aclose() 会注入 GeneratorExit（与同步生成器一致）
        print("  [gen] 收到 GeneratorExit")
    finally:
        print("  [gen] 资源释放（finally 保证执行）")


async def demo04_aclose():
    """④ aclose() 提前关闭，finally 保证清理"""
    print("\n④ aclose() 清理")

    gen = resource_gen()
    print("  取前 3 个:")
    count = 0
    async for val in gen:
        print(f"  {val}", end="  ")
        count += 1
        if count >= 3:
            break
    print()
    await gen.aclose()                   # 显式关闭，触发 finally


# ---------------------------------------------------------------------------
# ⑤ 实际场景：模拟异步分页拉取
# ---------------------------------------------------------------------------

async def fetch_page(page: int, size: int = 3) -> list[dict]:
    """模拟从 API 分页拉取数据（真实场景用 aiohttp）"""
    await asyncio.sleep(0.01)            # 模拟网络延迟
    start = page * size
    return [{"id": start + i, "value": (start + i) * 10} for i in range(size)]


async def paginated_items(total_pages: int):
    """异步生成器：逐页拉取，逐条 yield，调用方不感知分页"""
    for page in range(total_pages):
        items = await fetch_page(page)
        for item in items:
            yield item


async def demo05_pagination():
    """⑤ 实际场景：异步分页拉取，对调用方透明"""
    print("\n⑤ 异步分页拉取（3 页 × 每页 3 条）")

    async for item in paginated_items(total_pages=3):
        print(f"  id={item['id']:2d}  value={item['value']}")


async def main():
    await demo04_aclose()
    await demo05_pagination()


if __name__ == "__main__":
    asyncio.run(main())
