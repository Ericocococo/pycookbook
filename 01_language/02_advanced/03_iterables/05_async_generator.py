"""异步生成器 —— async def + yield

Python 3.12。
运行: python 05_async_generator.py

异步生成器 = async def 函数体中含 yield 表达式。
用 async for 消费，不能用普通 for。
不能有 return <value>（只能裸 return 或无 return）。

演示：
  ① 最简异步生成器
  ② 自定义异步迭代器（__aiter__ / __anext__）
  ③ 异步生成器表达式
  ④ aclose() 与 finally 清理
  ⑤ 实际场景：模拟异步分页拉取
"""

import asyncio

# 阶段模块：①②③ 在 async_generator_basics.py，④⑤ 在 async_generator_advanced.py
import async_generator_basics
import async_generator_advanced


# ---------------------------------------------------------------------------
# 主入口
# ---------------------------------------------------------------------------

async def main():
    await async_generator_basics.main()
    await async_generator_advanced.main()


if __name__ == "__main__":
    asyncio.run(main())
