# functools — 高阶函数工具

`functools` 提供操作函数本身的工具：缓存、偏应用、包装、泛化分发。
与 `itertools` 关注"如何迭代"不同，`functools` 关注"如何变换函数"。

| 文件 | 内容 |
|------|------|
| [01_partial.py](01_partial.py) | `partial`：固定部分参数，生成专用函数 |
| [02_wraps.py](02_wraps.py) | `wraps`/`update_wrapper`：装饰器中保留函数元信息 |
| [03_lru_cache.py](03_lru_cache.py) | `lru_cache`/`cache`：缓存纯函数结果，`cache_info`/`cache_clear` |
| [04_reduce.py](04_reduce.py) | `reduce`：累积归约，与 `accumulate` 对比，配合 `operator` |
| [05_singledispatch.py](05_singledispatch.py) | `singledispatch`：按第一个参数类型分发的泛函数 |
| [partial_basics.py](partial_basics.py) | 阶段模块（可单独运行）：`01_partial.py` 的①-④，基本用法、对象属性、等价写法与关键字参数 |
| [partial_scenarios.py](partial_scenarios.py) | 阶段模块（可单独运行）：`01_partial.py` 的⑤-⑦，预配置请求、批量校验与 partialmethod |
| [wraps_basics.py](wraps_basics.py) | 阶段模块（可单独运行）：`02_wraps.py` 的①-③，丢失元信息、@wraps 修复与复制属性 |
| [wraps_advanced.py](wraps_advanced.py) | 阶段模块（可单独运行）：`02_wraps.py` 的④-⑥，__wrapped__、update_wrapper 与 inspect.signature |
| [lru_cache_basics.py](lru_cache_basics.py) | 阶段模块（可单独运行）：`03_lru_cache.py` 的①-③，斐波那契、cache_info 与 maxsize |
| [lru_cache_scenarios.py](lru_cache_scenarios.py) | 阶段模块（可单独运行）：`03_lru_cache.py` 的④-⑦，哈希限制、记忆化 DP、昂贵计算与注意事项 |
| [reduce_basics.py](reduce_basics.py) | 阶段模块（可单独运行）：`04_reduce.py` 的①-④，等价展开、initializer、operator 与 accumulate 对比 |
| [reduce_scenarios.py](reduce_scenarios.py) | 阶段模块（可单独运行）：`04_reduce.py` 的⑤-⑦，嵌套取值、字典合并与函数组合 |
| [singledispatch_basics.py](singledispatch_basics.py) | 阶段模块（可单独运行）：`05_singledispatch.py` 的①-②，基本用法与多类型注册；提供 `process`/`stringify` |
| [singledispatch_method.py](singledispatch_method.py) | 阶段模块（可单独运行）：`05_singledispatch.py` 的③-④，singledispatchmethod 与 dispatch 查询 |
| [singledispatch_scenarios.py](singledispatch_scenarios.py) | 阶段模块（可单独运行）：`05_singledispatch.py` 的⑤-⑥，JSON 序列化扩展与替代 isinstance 链 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
# 入口脚本（按原顺序调用各阶段模块）
python 01_partial.py
python 02_wraps.py
python 03_lru_cache.py
python 04_reduce.py
python 05_singledispatch.py
# 阶段模块（可单独运行）
python partial_basics.py
python partial_scenarios.py
python wraps_basics.py
python wraps_advanced.py
python lru_cache_basics.py
python lru_cache_scenarios.py
python reduce_basics.py
python reduce_scenarios.py
python singledispatch_basics.py
python singledispatch_method.py
python singledispatch_scenarios.py
```

### partial_basics.py

- 作用：partial 固定位置/关键字参数、`.func/.args/.keywords` 属性、partial/lambda/def 对比（含 pickle 往返）、`sorted`/`int` 等常用关键字预设。
- 运行：`python partial_basics.py`
- 预期输出：各调用结果与等价写法一致；对象地址每次不同。`math.log` 的 base 是位置参数，演示里用模块级 `_log` 包装后再 partial，既实现关键字绑定也支持 pickle。

### partial_scenarios.py

- 作用：预绑定 method/timeout/headers 的请求函数、用 partial 批量生成范围校验函数、`partialmethod` 绑定类方法默认参数。
- 运行：`python partial_scenarios.py`
- 预期输出：GET/POST 的 url 与 timeout；年龄/分数/税率逐项 ✓/✗；Cell 的 set_alive→True、set_dead→False。

### wraps_basics.py

- 作用：对比无 @wraps 时 `__name__/__doc__/__annotations__` 丢失与加 @wraps 后恢复，并逐项检查 `WRAPPER_ASSIGNMENTS`。
- 运行：`python wraps_basics.py`
- 预期输出：① add 元信息变成 wrapper；② multiply 元信息恢复；③ 各属性均 ✓（`WRAPPER_ASSIGNMENTS` 的具体元组随 Python 版本略有差异）。

### wraps_advanced.py

- 作用：`__wrapped__` 与 `inspect.unwrap` 访问原函数、类装饰器用 `update_wrapper`、`inspect.signature` 恢复原签名。
- 运行：`python wraps_advanced.py`
- 预期输出：计时行耗时随机器变化；divide 保留原名称/docstring 且显示调用次数；signature 显示 create_user 的三个参数。

### lru_cache_basics.py

- 作用：lru_cache 加速斐波那契、`cache_info`/`cache_clear` 命中统计、`maxsize` 有限/无限缓存对比。
- 运行：`python lru_cache_basics.py`
- 预期输出：① fib(35) 无缓存毫秒级、有缓存几乎 0ms，fib(200) 正常输出；② 逐次命中/未命中统计；③ maxsize=2 时 currsize 保持 ≤2，@cache 的 5 个结果都在。

### lru_cache_scenarios.py

- 作用：不可哈希参数报错与 tuple 转换、记忆化网格路径计数、昂贵文本分析命中缓存、副作用函数不适用的注意事项。
- 运行：`python lru_cache_scenarios.py`
- 预期输出：④ 传 list 抛 TypeError，tuple 转换后成功；⑤ 路径数 6/70/48620 等并打印缓存统计；⑥ 第三次耗时约 0ms；⑦ 两次取时间相同。

### reduce_basics.py

- 作用：reduce 等价展开与逐步打印、initializer 作用（空序列异常/默认值）、operator 替代 lambda、reduce 与 accumulate 对比。
- 运行：`python reduce_basics.py`
- 预期输出：手动/reduce/sum 均为 15；initializer 100 与空序列返回 0；字典 `|` 合并结果；accumulate 前缀和与 reduce 最终值对照。

### reduce_scenarios.py

- 作用：reduce 逐层安全取嵌套字典、按优先级合并多个字典、用 reduce 实现 compose/pipe 函数组合。
- 运行：`python reduce_scenarios.py`
- 预期输出：city=北京、zip=100000、不存在键返回 default；合并后的 4 个配置项及 `|` 等价 True；shout/whisper 均输出 `HELLO, WORLD!!!`。

### singledispatch_basics.py

- 作用：按 int/float/str/list 分发 `process`，一次注册多类型（数值/日期）与 bool 优先匹配的 `stringify`。
- 运行：`python singledispatch_basics.py`
- 预期输出：① 各类型格式化结果，dict 抛 NotImplementedError；② bool 输出 是/否，日期格式化为年月日/时分秒。

### singledispatch_method.py

- 作用：`singledispatchmethod` 按参数类型格式化输出，以及 `process.dispatch(type)` 查询实际分发到的实现。
- 运行：`python singledispatch_method.py`
- 预期输出：③ 各类值对应的 `[整数]/[浮点]/[字符串]/[序列]/[未知类型]` 格式；④ 打印 int/float/str/list/dict/bool 对应的实现名。

### singledispatch_scenarios.py

- 作用：注册 datetime/date/Decimal/set 的 JSON 序列化扩展，以及用 singledispatch 替代长 isinstance 链渲染组件。
- 运行：`python singledispatch_scenarios.py`
- 预期输出：⑤ 打印带 ISO 日期、float 金额与有序 tags 的 JSON；⑥ 标题与嵌套列表渲染为 span/div。

## 核心概念

| 工具 | 一句话 |
|------|--------|
| `partial(func, *args, **kwargs)` | 预设部分参数，返回新的可调用对象 |
| `@wraps(func)` | 把 `func` 的 `__name__`/`__doc__`/`__wrapped__` 复制给包装函数 |
| `@lru_cache(maxsize=128)` | LRU 缓存：相同参数不重复计算，maxsize=None 则无上限 |
| `@cache` | Python 3.9+，等价于 `@lru_cache(maxsize=None)` |
| `reduce(func, it, init)` | 从左到右归约为单个值 |
| `@singledispatch` | 根据第一个参数的类型选择不同实现 |

## 核心速查

```python
from functools import partial, wraps, lru_cache, cache, reduce, singledispatch

# partial
from urllib.request import urlopen
get_json = partial(urlopen, timeout=5)

# wraps（装饰器标配）
def my_deco(func):
    @wraps(func)
    def wrapper(*a, **kw): return func(*a, **kw)
    return wrapper

# lru_cache
@lru_cache(maxsize=256)
def fib(n): return n if n < 2 else fib(n-1) + fib(n-2)
fib.cache_info()      # CacheInfo(hits=..., misses=..., maxsize=256, currsize=...)

# reduce
reduce(lambda a, b: a * b, [1, 2, 3, 4])   # 24

# singledispatch
@singledispatch
def process(arg): raise NotImplementedError
@process.register(int)
def _(arg): return arg * 2
@process.register(str)
def _(arg): return arg.upper()
```
