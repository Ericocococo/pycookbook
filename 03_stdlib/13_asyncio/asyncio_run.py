"""asyncio 启动入口 —— asyncio.run 事件循环

Python 3.12。
运行: python asyncio_run.py
（由 01_basic.py 按顺序调用；也可单独运行）

演示：
  ⑤ asyncio.run：启动事件循环，跑完协程后关闭循环
"""
import asyncio


# ---------------------------------------------------------------------------
# ⑤ asyncio.run
# ---------------------------------------------------------------------------

def demo05_run():
    """⑤ asyncio.run() 创建事件循环、跑完协程、关闭循环"""
    print("\n⑤ asyncio.run 事件循环")

    async def main():
        print("  事件循环在跑")
        await asyncio.sleep(0.01)
        print("  跑完了")
        return "结果"

    result = asyncio.run(main())
    print(f"  返回值: {result}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo05_run()


if __name__ == "__main__":
    main()
