# asyncio —— 异步 IO 与协程

Python 单线程 + 协程切换模型，适合 IO 密集型任务（网络、文件、子进程），不适合 CPU 密集型。

| 文件 | 内容 |
|------|------|
| `01_basic.py` | 入口 · async def、await、asyncio.gather 并发、串行 vs 并发对比、asyncio.run |
| `asyncio_basics.py` | 阶段模块（可单独运行）· async def / await / gather / 串行 vs 并发 |
| `asyncio_run.py` | 阶段模块（可单独运行）· asyncio.run 事件循环 |
| `02_advanced.py` | 入口 · run_in_executor 阻塞丢线程池、async for 异步迭代、async with 异步上下文、Future 永久挂起 |
| `asyncio_advanced.py` | 阶段模块（可单独运行）· run_in_executor / async for / async with |
| `asyncio_yield_await.py` | 阶段模块（可单独运行）· yield / await / async yield 三种暂停机制对比 |
| `asyncio_future.py` | 阶段模块（可单独运行）· asyncio.Future 永久挂起 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
# 入口：按顺序运行全部 demo
python 01_basic.py
python 02_advanced.py

# 阶段模块：可单独运行，按学习顺序
python asyncio_basics.py
python asyncio_run.py
python asyncio_advanced.py
python asyncio_yield_await.py
python asyncio_future.py
```

两个入口当前都只启用 ⑤（①–④ 默认注释），可取消入口注释或单独运行阶段模块。`asyncio_basics.py` 完整运行约 10 秒（gather 1.5 秒、串行 6 秒、并发 3 秒），其余阶段模块约 1 秒内结束。

### asyncio_basics.py

运行：`python asyncio_basics.py`

内容：基础 ①–④ —— async def 对比普通函数、await 暂停等待、gather 并发、串行 vs 并发对比。

预期输出：普通函数直接返回 str、协程调用得到 coroutine 后经 run() / await 拿到结果；gather 并发下载 a/b/c 约 1.5 秒完成；串行耗时约 6.0 秒、并发约 3.0 秒。

### asyncio_run.py

运行：`python asyncio_run.py`

内容：基础 ⑤ —— asyncio.run 创建事件循环、运行协程并关闭循环。

预期输出：`事件循环在跑`、`跑完了`、`返回值: 结果`。

### asyncio_advanced.py

运行：`python asyncio_advanced.py`

内容：进阶 ①–③ —— run_in_executor 丢线程池、async for 异步迭代、async with 异步上下文。

预期输出：默认池 / 自定义池 / 并发两个阻塞读结果；async for 收到 `消息0`–`消息3`；async with 输出 `连接中...`、`已连接`、`发送: hello`、`关闭连接`。

### asyncio_yield_await.py

运行：`python asyncio_yield_await.py`

内容：进阶 ④ —— yield 同步生成器、await 异步等待、async yield 异步生成器三种暂停机制。

预期输出：yield 逐个产出 0 / 1；await 等待 hello 后拿到 `HELLO`；async yield 依次 `await 开始 A` → 产出 A → `await 开始 B` → 产出 B，末尾给出三类机制对比说明。

### asyncio_future.py

运行：`python asyncio_future.py`

内容：进阶 ⑤ —— `await asyncio.Future()` 永久挂起，让服务端保持运行。

预期输出：`服务器启动中...`、`服务器就绪，等待请求...` 以及实际服务端写法说明（演示中不真正永久挂起）。

## 适用

- 网络服务端、WebSocket 桥接
- 大量并发 IO 请求（爬虫、API 调用）
- 子进程通信、管道读写

## 不适用

- CPU 密集计算 → `multiprocessing` 或 `concurrent.futures.ProcessPoolExecutor`
- 已有大量同步代码且不想改 → 维持 `threading` 即可

## 核心速查

```python
import asyncio

# 定义与执行
async def main():
    return 42

result = asyncio.run(main())            # 启动事件循环

# 并发：同时跑 N 个协程
results = await asyncio.gather(
    fetch(url1),
    fetch(url2),
)

# 阻塞函数丢线程池
loop = asyncio.get_event_loop()
data = await loop.run_in_executor(None, blocking_read, arg)

# 服务端永久挂起
await asyncio.Future()                  # 等价于永久不退出

# 异步迭代（WebSocket 消息流）
async for msg in websocket:
    process(msg)

# 异步上下文（自动管理连接）
async with websockets.connect(url) as ws:
    await ws.send("hello")
```
