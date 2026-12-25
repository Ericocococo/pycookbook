# 迭代体系

Python 的迭代体系是一套基于协议的设计：任何实现了 `__iter__` / `__next__` 的对象都能被 `for` 消费。
生成器是迭代器的语法糖，`yield from` 进一步简化了委托，异步生成器将整套机制搬到 `async/await` 世界。

| 文件 | 内容 |
|------|------|
| [01_protocol.py](01_protocol.py) | Iterable / Iterator 协议，手写 `__iter__`/`__next__`，`for` 循环底层 |
| [protocol_basics.py](protocol_basics.py) | 阶段模块（可单独运行）：①-② `for` 循环展开、手写迭代器 `CountDown` |
| [protocol_iterable.py](protocol_iterable.py) | 阶段模块（可单独运行）：③-⑤ Iterable vs Iterator、`collections.abc` 检查、`chunked` 分块迭代 |
| [02_generator_func.py](02_generator_func.py) | 生成器函数，`yield`，`send`，惰性求值的内存优势 |
| [generator_basics.py](generator_basics.py) | 阶段模块（可单独运行）：①-③ 执行流程、内存对比、`send()` 双向通道 |
| [generator_advanced.py](generator_advanced.py) | 阶段模块（可单独运行）：④-⑥ `throw()`、`close()`、惰性数据管道 |
| [03_generator_expr.py](03_generator_expr.py) | 生成器表达式 `(x for x in ...)`，与列表推导式对比 |
| [genexpr_basics.py](genexpr_basics.py) | 阶段模块（可单独运行）：①-③ 语法对比、内存对比、惰性求值 |
| [genexpr_advanced.py](genexpr_advanced.py) | 阶段模块（可单独运行）：④-⑥ 链式组合、配合内置函数、只能遍历一次 |
| [04_yield_from.py](04_yield_from.py) | `yield from`，委托子生成器，透传 `send`/`throw`/`return` |
| [yield_from_basics.py](yield_from_basics.py) | 阶段模块（可单独运行）：①-③ 替代 for-yield、透传 `send` 与 `return` 值 |
| [yield_from_advanced.py](yield_from_advanced.py) | 阶段模块（可单独运行）：④-⑥ 透传 `throw`、树形扁平化、生成器协程链 |
| [05_async_generator.py](05_async_generator.py) | `async def + yield`，异步生成器，`async for`，`__aiter__`/`__anext__` |
| [async_generator_basics.py](async_generator_basics.py) | 阶段模块（可单独运行）：①-③ 最简异步生成器、自定义异步迭代器、异步生成器表达式 |
| [async_generator_advanced.py](async_generator_advanced.py) | 阶段模块（可单独运行）：④-⑤ `aclose()` 清理、模拟异步分页拉取 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
python 01_protocol.py            # 入口：按顺序执行 ①-⑤
python protocol_basics.py        # 阶段模块：①-②
python protocol_iterable.py      # 阶段模块：③-⑤
python 02_generator_func.py      # 入口：按顺序执行 ①-⑥
python generator_basics.py       # 阶段模块：①-③
python generator_advanced.py     # 阶段模块：④-⑥
python 03_generator_expr.py      # 入口：按顺序执行 ①-⑥
python genexpr_basics.py         # 阶段模块：①-③
python genexpr_advanced.py       # 阶段模块：④-⑥
python 04_yield_from.py          # 入口：按顺序执行 ①-⑥
python yield_from_basics.py      # 阶段模块：①-③
python yield_from_advanced.py    # 阶段模块：④-⑥
python 05_async_generator.py     # 入口：按顺序执行 ①-⑤
python async_generator_basics.py # 阶段模块：①-③
python async_generator_advanced.py # 阶段模块：④-⑤
```

### protocol_basics.py

- 运行命令：`python protocol_basics.py`
- 内容：演示 ① 手动 `iter()` / `next()` 展开 `for` 循环、② 手写迭代器类 `CountDown`
- 输出要点：逐个打印 `item` 与倒数数字；`CountDown` 耗尽后再迭代得到空列表。

### protocol_iterable.py

- 运行命令：`python protocol_iterable.py`
- 内容：演示 ③ 可迭代对象 `NumberRange` 与迭代器 `RangeIterator` 的区别、④ `collections.abc` 协议检查、⑤ `chunked()` 分块迭代
- 输出要点：`NumberRange` 可多次 `list()`；`RangeIterator` 耗尽后 `next()` 抛 `StopIteration`；输出各对象的 `Iterable` / `Iterator` 标志，以及 `chunked(range(1, 12), 4)` 的 3 个批次。

### generator_basics.py

- 运行命令：`python generator_basics.py`
- 内容：演示 ① 最简生成器执行流程、② 生成器与列表的内存对比、③ `send()` 双向通道
- 输出要点：生成器对象 repr 含内存地址，每次运行可能不同；`sys.getsizeof` 显示 list 远大于 generator；`echo_gen` 响应 `next()` / `send("hello")` / `send("world")`。

### generator_advanced.py

- 运行命令：`python generator_advanced.py`
- 内容：演示 ④ `throw()` 注入异常、⑤ `close()` 提前终止并触发 `finally`、⑥ 多个生成器串联的惰性数据管道
- 输出要点：`safe_gen.throw(ValueError, "出错了")` 返回捕获后的消息；`close()` 打印资源释放；管道把配置文本解析为 `(key, value)` 并逐行打印。

### genexpr_basics.py

- 运行命令：`python genexpr_basics.py`
- 内容：演示 ① 列表推导式与生成器表达式语法/类型对比、② 内存对比、③ 惰性求值
- 输出要点：生成器表达式 repr 含内存地址，每次运行可能不同；`expensive()` 只在 `next()` 时打印 `[计算]`；`sys.getsizeof` 对比 list 与 generator。

### genexpr_advanced.py

- 运行命令：`python genexpr_advanced.py`
- 内容：演示 ④ 多个生成器表达式串联、⑤ 配合 `sum` / `any` / `all` / `max`、⑥ 生成器只能遍历一次
- 输出要点：链式管道输出过滤后的大写字符串；`sum(x * x for x in nums)` 求平方和；第二次 `list(gen)` 返回空列表。

### yield_from_basics.py

- 运行命令：`python yield_from_basics.py`
- 内容：演示 ① `yield from` 替代 for-yield、② 透传 `send()` 值、③ 子生成器 `return` 值
- 输出要点：`chain_manual` 与 `chain_yield_from` 展开结果一致；`send(10)` / `send(20)` 累计为 30；`report([10, 20, 30])` 最终打印 `合计: 60`。

### yield_from_advanced.py

- 运行命令：`python yield_from_advanced.py`
- 内容：演示 ④ `throw()` 透传到子生成器、⑤ 递归 `yield from` 展平嵌套结构、⑥ 生产者→过滤→变换协程链
- 输出要点：`resilient_outer.throw(ValueError, "外部注入")` 由子生成器捕获；`flatten` 展平混合列表/元组；协程链输出偶数的平方列表。

### async_generator_basics.py

- 运行命令：`python async_generator_basics.py`
- 内容：演示 ① 最简异步生成器 `async_range` 与 `anext()` / `aclose()`、② 手写异步迭代器 `AsyncCounter`、③ 异步生成器表达式
- 输出要点：`async for` 收集 0-4；`AsyncCounter(5)` 求和为 10；异步推导式输出平方与偶数列表。

### async_generator_advanced.py

- 运行命令：`python async_generator_advanced.py`
- 内容：演示 ④ `aclose()` 触发 `GeneratorExit` / `finally` 清理、⑤ 模拟异步分页拉取 `fetch_page` / `paginated_items`
- 输出要点：取前 3 个值后 `aclose()` 打印收到 `GeneratorExit` 与资源释放；分页输出 3 页 × 每页 3 条的 `id` 与 `value`。

## 核心概念

| 术语 | 含义 |
|------|------|
| **Iterable** | 实现了 `__iter__()` 的对象，每次调用返回一个新迭代器；可反复消费 |
| **Iterator** | 实现了 `__iter__()` + `__next__()` 的对象；一次性，消费完抛 `StopIteration` |
| **Generator** | 用 `yield` 实现的迭代器；暂停/恢复执行，天然惰性 |
| **yield from** | 把迭代委托给子迭代器，同时透传 `send`/`throw`/`return` 值 |
| **async generator** | `async def` + `yield` 组合；用 `async for` 消费，不能有 `return value` |

## 适用

- 数据量大或来源无穷时用生成器（惰性，按需计算，节省内存）
- 管道式数据处理（多个生成器串联，零中间列表）
- 实现自定义容器类，让它支持 `for` 循环
- 异步 I/O 场景下逐批拉取数据

## 不适用

- 需要随机下标访问（`seq[i]`）—— 用列表
- 需要多次遍历同一份数据 —— 用列表（生成器只能走一遍）
- 数据量小且已在内存中 —— 列表推导式更直观

## 核心速查

```python
# for 循环等价展开
it = iter(iterable)          # 调用 __iter__
while True:
    try:
        item = next(it)      # 调用 __next__
    except StopIteration:
        break

# 生成器函数
def countdown(n):
    while n > 0:
        yield n              # 暂停，返回值给调用方
        n -= 1               # 恢复时从这里继续

# 生成器表达式（惰性）
gen = (x * x for x in range(10**6))  # 不立即计算

# yield from（委托）
def chain(a, b):
    yield from a
    yield from b

# 检查类型（正式方式）
from collections.abc import Iterable, Iterator, Generator
isinstance([], Iterable)             # True
isinstance(iter([]), Iterator)       # True
```
