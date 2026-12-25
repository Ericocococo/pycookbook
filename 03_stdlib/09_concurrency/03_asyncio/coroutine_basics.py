"""asyncio —— 协程基础：async/await、asyncio.run 与让出控制权

标准库。Python 3.12。
运行: python coroutine_basics.py（也可由 01_coroutine.py 顺序调用）

协程（coroutine）是可以暂停和恢复的函数。
asyncio 用单线程事件循环调度协程，在 IO 等待时切换到其他协程，
实现高并发而不需要多线程/进程的开销。

演示：
  ① async / await 基础
  ② asyncio.run：运行协程入口
  ③ await 的含义：让出控制权
"""
import asyncio
import time


def demo01_syntax():
    """① async / await 语法

    术语：
      async def   定义协程函数（返回协程对象，不是立即执行）
      await       挂起当前协程，等待右侧的可等待对象完成
                  可等待对象：协程 / Task / Future
      事件循环     asyncio 的调度核心，负责运行协程、处理 IO 事件
    """
    print("① async/await 语法")

    async def hello():
        print("  hello 协程开始")
        await asyncio.sleep(0)   # 让出控制权（即使等待时间为 0）
        print("  hello 协程结束")
        return "done"

    # 调用 async def 不会执行，只返回协程对象
    coro = hello()
    print(f"  hello() 返回的是: {type(coro).__name__}（协程对象，还没执行）")
    coro.close()   # 不再使用这个协程对象，显式关闭避免 RuntimeWarning

    # 用 asyncio.run 运行
    result = asyncio.run(hello())
    print(f"  运行结果: {result!r}")


def demo02_asyncio_run():
    """② asyncio.run：程序入口

    asyncio.run(coro) 是运行协程的标准方式（Python 3.7+）：
      1. 创建新的事件循环
      2. 运行 coro 直到完成
      3. 关闭事件循环，清理资源

    每个程序通常只调用一次 asyncio.run（在最顶层）。
    不能在已运行的事件循环里调用 asyncio.run（会报错）。
    """
    print("\n② asyncio.run")

    async def main():
        print("  协程开始执行")
        result = 1 + 1
        print(f"  计算结果: {result}")
        return result

    result = asyncio.run(main())
    print(f"  asyncio.run 返回: {result}")


def demo03_await_meaning():
    """③ await 的含义：让出控制权

    await 不是"等待"（阻塞），而是"把控制权还给事件循环"：
      - 当前协程挂起，事件循环可以去运行其他协程
      - 等待的操作完成后，事件循环恢复当前协程

    对比 time.sleep（阻塞）和 asyncio.sleep（不阻塞）：
    """
    print("\n③ await vs 阻塞")

    async def blocking_demo():
        print("  [阻塞 sleep] 开始，整个事件循环被卡住")
        time.sleep(0.1)    # 阻塞！其他协程无法运行
        print("  [阻塞 sleep] 结束")

    async def async_demo():
        print("  [异步 sleep] 开始，事件循环可以运行其他协程")
        await asyncio.sleep(0.1)   # 不阻塞，让出控制权
        print("  [异步 sleep] 结束")

    asyncio.run(blocking_demo())
    asyncio.run(async_demo())


def main():
    """顺序运行本阶段全部 demo"""
    demo01_syntax()
    demo02_asyncio_run()
    demo03_await_meaning()


if __name__ == "__main__":
    main()
