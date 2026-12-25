"""contextlib 工具阶段 3 —— 异步上下文管理器

Python 3.12。
运行: python contextlib_async.py
（由 03_contextlib_tools.py 按顺序调用；也可单独运行）

演示：
  ⑥ async with + @asynccontextmanager
"""

import asyncio
from contextlib import asynccontextmanager


# ---------------------------------------------------------------------------
# ⑥ async with + @asynccontextmanager
# ---------------------------------------------------------------------------

@asynccontextmanager
async def async_managed_connection(url: str):
    """异步上下文管理器：连接异步数据库"""
    print(f"  [AsyncCM] 建立连接: {url}")
    await asyncio.sleep(0.01)           # 模拟异步连接
    try:
        yield {"url": url, "connected": True}
    finally:
        await asyncio.sleep(0.01)       # 模拟异步关闭
        print(f"  [AsyncCM] 关闭连接: {url}")


@asynccontextmanager
async def async_transaction(conn: dict):
    """异步事务"""
    print("  [AsyncTx] BEGIN")
    try:
        yield conn
        print("  [AsyncTx] COMMIT")
    except Exception as e:
        print(f"  [AsyncTx] ROLLBACK ({e})")
        raise


async def demo06_async_cm():
    """⑥ async with + @asynccontextmanager"""
    print("\n⑥ 异步上下文管理器")

    # 单个 async with
    async with async_managed_connection("postgresql://localhost/mydb") as conn:
        print(f"  连接对象: {conn}")

    # 嵌套 async with（模拟事务）
    print()
    async with async_managed_connection("postgresql://localhost/mydb") as conn:
        async with async_transaction(conn) as tx:
            print(f"  在事务内执行 SQL: SELECT 1")

    # 失败回滚
    print()
    try:
        async with async_managed_connection("postgresql://localhost/mydb") as conn:
            async with async_transaction(conn) as tx:
                raise RuntimeError("业务异常")
    except RuntimeError:
        print("  RuntimeError 在外部被捕获")


async def async_main():
    await demo06_async_cm()


def main():
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
