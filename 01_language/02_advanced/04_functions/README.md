# 函数高阶语法

Python 函数是一等对象：可以赋值给变量、作为参数传递、作为返回值返回。
这一特性衍生出闭包和装饰器两大模式，是 Python 元编程的入门台阶。

| 文件 | 内容 |
|------|------|
| [01_higher_order.py](01_higher_order.py) | 高阶函数：`map`/`filter`/`sorted` + 自定义，函数作为一等对象 |
| [higher_order_basics.py](higher_order_basics.py) | 阶段模块（可单独运行）：①②内置高阶函数与工厂模式 |
| [higher_order_pipeline.py](higher_order_pipeline.py) | 阶段模块（可单独运行）：③④⑤自定义组合、分发表与策略模式 |
| [02_lambda.py](02_lambda.py) | `lambda` 匿名函数，适用场景与限制 |
| [lambda_basics.py](lambda_basics.py) | 阶段模块（可单独运行）：①②③语法、`key` 函数与回调场景 |
| [lambda_pitfalls.py](lambda_pitfalls.py) | 阶段模块（可单独运行）：④⑤不适用场景与循环陷阱 |
| [03_closure.py](03_closure.py) | 闭包，自由变量捕获，`nonlocal`，经典陷阱 |
| [closure_basics.py](closure_basics.py) | 阶段模块（可单独运行）：①②③自由变量捕获、`__closure__`、`nonlocal` |
| [closure_patterns.py](closure_patterns.py) | 阶段模块（可单独运行）：④⑤⑥工厂模式、循环陷阱、闭包 vs 类 |
| [04_decorator.py](04_decorator.py) | 无参装饰器，`@wraps`，计时 / 日志 / 重试 demo |
| [decorator_basics.py](decorator_basics.py) | 阶段模块（可单独运行）：①②③装饰器本质、`@wraps`、计时器 |
| [decorator_practical.py](decorator_practical.py) | 阶段模块（可单独运行）：④⑤日志、重试 |
| [decorator_stacking.py](decorator_stacking.py) | 阶段模块（可单独运行）：⑥堆叠多个装饰器 |
| [05_decorator_args.py](05_decorator_args.py) | 带参装饰器（三层嵌套），可选参数装饰器 |
| [decorator_args_basics.py](decorator_args_basics.py) | 阶段模块（可单独运行）：①②三层嵌套、带参重试 |
| [decorator_args_patterns.py](decorator_args_patterns.py) | 阶段模块（可单独运行）：③④权限控制、简化缓存 |
| [decorator_args_optional.py](decorator_args_optional.py) | 阶段模块（可单独运行）：⑤可选参数装饰器 |
| [06_class_decorator.py](06_class_decorator.py) | 类实现装饰器（`__call__`），用装饰器修改类 |
| [class_decorator_basics.py](class_decorator_basics.py) | 阶段模块（可单独运行）：①②③用类实现装饰器 |
| [class_decorator_on_class.py](class_decorator_on_class.py) | 阶段模块（可单独运行）：④⑤⑥装饰类自身 |
| [07_star_unpack.py](07_star_unpack.py) | `*` / `**`：收集参数、解包调用、赋值捕获、合并序列/字典、仅限关键字/位置参数 |
| [star_unpack_basics.py](star_unpack_basics.py) | 阶段模块（可单独运行）：①②③收集参数、调用解包、赋值解包 |
| [star_unpack_advanced.py](star_unpack_advanced.py) | 阶段模块（可单独运行）：④⑤⑥字面量合并、仅限关键字/位置参数 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
# 入口：按顺序调用阶段模块
python 01_higher_order.py
python 02_lambda.py
python 03_closure.py
python 04_decorator.py
python 05_decorator_args.py
python 06_class_decorator.py
python 07_star_unpack.py

# 阶段模块：可单独运行
python higher_order_basics.py
python higher_order_pipeline.py
python lambda_basics.py
python lambda_pitfalls.py
python closure_basics.py
python closure_patterns.py
python decorator_basics.py
python decorator_practical.py
python decorator_stacking.py
python decorator_args_basics.py
python decorator_args_patterns.py
python decorator_args_optional.py
python class_decorator_basics.py
python class_decorator_on_class.py
python star_unpack_basics.py
python star_unpack_advanced.py
```

### higher_order_basics.py

- 命令：`python higher_order_basics.py`
- 内容：高阶函数阶段 1（演示 ①②），`map`/`filter`/`sorted` 等内置高阶函数与返回函数的工厂。
- 输出要点：按「① 内置高阶函数」「② 工厂模式」打印平方、过滤、排序结果及 `double(5)` 等调用结果。

### higher_order_pipeline.py

- 命令：`python higher_order_pipeline.py`
- 内容：高阶函数阶段 2（演示 ③④⑤），自定义 `apply_twice`/`compose`/`pipeline`、分发表与折扣策略模式。
- 输出要点：打印组合/管道结果、`add(3, 4)` 等分发表结果，以及 4 种折扣策略的金额。

### lambda_basics.py

- 命令：`python lambda_basics.py`
- 内容：lambda 阶段 1（演示 ①②③），lambda 语法、`key` 函数、回调与 `map`/`filter` 用法。
- 输出要点：对比 lambda 与 `def`、多字段排序、`groupby` 分组、回调链结果与 hex 列表。

### lambda_pitfalls.py

- 命令：`python lambda_pitfalls.py`
- 内容：lambda 阶段 2（演示 ④⑤），复杂逻辑改用 `def`、循环中 lambda 捕获变量的坑与两种修复写法。
- 输出要点：先给出「④ 不适用场景」分类结果，再对比坏写法 `14` 与好写法 `10/13`。

### closure_basics.py

- 命令：`python closure_basics.py`
- 内容：闭包阶段 1（演示 ①②③），自由变量捕获、`__closure__`/cell 与 `nonlocal` 计数器。
- 输出要点：打印捕获的 `message`、`square(4)=16`、计数器递增与 `reset` 结果；`__closure__` 中的内存地址每次运行不同。

### closure_patterns.py

- 命令：`python closure_patterns.py`
- 内容：闭包阶段 2（演示 ④⑤⑥），工厂函数、循环闭包陷阱与闭包/类计数器对比。
- 输出要点：打印倍数/范围校验、坏写法 `[2, 2, 2]` 与修复结果，以及类计数器输出。

### decorator_basics.py

- 命令：`python decorator_basics.py`
- 内容：无参装饰器阶段 1（演示 ①②③），装饰器本质、`@wraps` 保留元信息、计时器装饰器。
- 输出要点：打印大写结果、`__name__`/`__doc__`/`__wrapped__` 对比与 `slow_sum` 耗时；耗时数值与函数地址随运行变化。

### decorator_practical.py

- 命令：`python decorator_practical.py`
- 内容：无参装饰器阶段 2（演示 ④⑤），日志装饰器与固定 3 次重试装饰器。
- 输出要点：打印调用/返回日志，以及 `flaky_api` 前两次失败、第三次成功的过程。

### decorator_stacking.py

- 命令：`python decorator_stacking.py`
- 内容：无参装饰器阶段 3（演示 ⑥），`@bold` + `@italic` 堆叠顺序与嵌套 `@mark` 进入/退出顺序。
- 输出要点：`say('hello')` 输出 `**_hello_**`，随后 A→B→C→target→C→B→A 的进出日志。

### decorator_args_basics.py

- 命令：`python decorator_args_basics.py`
- 内容：带参装饰器阶段 1（演示 ①②），三层嵌套装饰器 `@repeat(3)` 与可配置重试 `@retry`。
- 输出要点：打印重复问候与 `200 OK`，重试过程显示第 1/4、第 2/4 次失败后第 3 次成功。

### decorator_args_patterns.py

- 命令：`python decorator_args_patterns.py`
- 内容：带参装饰器阶段 2（演示 ③④），角色权限装饰器与简化缓存装饰器。
- 输出要点：打印允许/拒绝访问、`PermissionError`，以及缓存 `miss`/`hit` 与 `expensive` 结果。

### decorator_args_optional.py

- 命令：`python decorator_args_optional.py`
- 内容：带参装饰器阶段 3（演示 ⑤），`@optional_debug` 同时支持 `@deco` 与 `@deco(verbose=True)`。
- 输出要点：`add(1, 2)` 静默返回 `3`，`mul(3, 4)` 打印 DEBUG 调用/返回后得到 `12`。

### class_decorator_basics.py

- 命令：`python class_decorator_basics.py`
- 内容：类装饰器阶段 1（演示 ①②③），用类实现无参/带参装饰器与 `__get__` 方法绑定。
- 输出要点：打印 `greet` 调用计数、限速拦截信息与 `process('hello')` 的结果。

### class_decorator_on_class.py

- 命令：`python class_decorator_on_class.py`
- 内容：类装饰器阶段 2（演示 ④⑤⑥），装饰类自身实现 `auto_repr`、单例与插件注册表。
- 输出要点：打印 `Point`/`Color` 的 repr、`db1 is db2: True`，以及三类事件的分发结果。

### star_unpack_basics.py

- 命令：`python star_unpack_basics.py`
- 内容：`*` / `**` 阶段 1（演示 ①②③），`*args`/`**kwargs` 收集、调用侧解包与赋值解包。
- 输出要点：打印参数元组/字典、`add(*[1,2,3])` 结果、`first/rest` 与变量交换结果。

### star_unpack_advanced.py

- 命令：`python star_unpack_advanced.py`
- 内容：`*` / `**` 阶段 2（演示 ④⑤⑥），字面量合并、仅限关键字参数与仅限位置参数。
- 输出要点：打印合并后的列表/元组/集合/字典、关键字参数校验错误提示与 `Point(10, 20)`。

## 核心概念

| 术语 | 含义 |
|------|------|
| **高阶函数** | 接收函数作为参数，或返回函数作为结果 |
| **闭包** | 内层函数捕获了外层作用域的自由变量，外层函数返回后变量仍存活 |
| **装饰器** | 接收函数并返回新函数的高阶函数；`@deco` 是语法糖 |
| **`nonlocal`** | 在闭包内声明变量来自外层作用域，允许赋值（不声明只能读） |

## 适用

- 行为参数化（把策略作为函数传入，避免大量 `if/elif`）
- 横切关注点（日志、计时、鉴权、重试）用装饰器集中处理
- 工厂模式：用闭包生成"预设了某些参数"的函数

## 不适用

- 逻辑复杂时用普通函数而非 `lambda`（可读性优先）
- 装饰器不要处理业务逻辑，只做"围绕"目标函数的横切工作

## 核心速查

```python
# 高阶函数
sorted(data, key=lambda x: x.age)
list(map(str, [1, 2, 3]))
list(filter(None, [0, 1, "", "a"]))

# 闭包
def make_adder(n):
    def adder(x):
        return x + n      # n 是自由变量
    return adder
add5 = make_adder(5)

# 无参装饰器
from functools import wraps
def log(func):
    @wraps(func)          # 保留 __name__/__doc__ 等
    def wrapper(*args, **kwargs):
        print(f"调用 {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@log
def greet(name): ...

# 带参装饰器
def repeat(times):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for _ in range(times):
                func(*args, **kwargs)
        return wrapper
    return decorator

@repeat(3)
def hello(): print("hi")
```
