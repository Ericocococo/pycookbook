# typing —— Python 类型注解模块

`typing` 提供类型标注语法，配合 Pyright/mypy 做静态检查，运行时零开销。

| 文件 | 内容 |
|------|------|
| `01_basic.py` | 类型推断、显式注解、类型收窄、Optional、Any 传染性 |
| `02_advanced.py` | Union、Literal、TypedDict、Final、assert_type |
| `03_generics_protocol.py` | 入口 · 泛型函数/类（TypeVar/Generic）、Bound、Protocol 结构子类型 |
| `typing_generics.py` | 阶段模块（可单独运行）· 泛型函数 / 多 TypeVar / 泛型类 / Bound |
| `typing_protocol.py` | 阶段模块（可单独运行）· Protocol 结构子类型 / 标准库 Protocol / Iterator[T] |
| `04_guards_overload.py` | 入口 · TypeGuard 自定义守卫、Overload 函数重载、递归类型别名 |
| `typing_guards.py` | 阶段模块（可单独运行）· TypeGuard / TypeIs / Overload |
| `typing_practical.py` | 阶段模块（可单独运行）· TypedDict + TypeGuard 实战 / 递归类型别名 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
# 入口：按顺序运行全部 demo
python 01_basic.py
python 02_advanced.py
python 03_generics_protocol.py
python 04_guards_overload.py

# 阶段模块：可单独运行，按学习顺序
python typing_generics.py
python typing_protocol.py
python typing_guards.py
python typing_practical.py
```

阶段模块可另用 pyright 做类型检查，如 `pyright typing_generics.py`。

### typing_generics.py

运行：`python typing_generics.py`

内容：泛型 ①–④ —— 泛型函数、多 TypeVar、泛型类 Stack、Bound TypeVar。

预期输出：`first([1,2,3])` 为 1、`first(['a','b','c'])` 为 a；`pair(1, 'one')` 与 `pair('a', 'b')`；`int_stack.pop()` 为 2、`str_stack.pop()` 为 hello；`double(5)` 为 10、`double(3.14)` 为 6.28。

### typing_protocol.py

运行：`python typing_protocol.py`

内容：结构子类型 ⑤–⑦ —— Protocol 鸭子类型、标准库 Protocol（Sequence）、Iterator[T]。

预期输出：`⭕ 画一个圆` 与 `⬛ 画一个正方形`；`process` 接受 tuple / list 输出 `a, b, c` / `x, y`；`count_up_to(5)` 输出 `[0, 1, 2, 3, 4]`。

### typing_guards.py

运行：`python typing_guards.py`

内容：守卫与重载 ①–③ —— TypeGuard 自定义类型守卫、TypeIs、`@overload` 函数重载。

预期输出：字符串与整型的收窄分支输出 `HELLO, 长度=5`、`非字符串: int` 等；猫狗分支输出 `汪汪!`、`喵~`；overload 的 double 分别返回 42 (int)、'haha' (str)、[2, 4, 6] (list)。

### typing_practical.py

运行：`python typing_practical.py`

内容：实战 ④–⑤ —— TypeGuard + TypedDict 校验外部 dict、递归 JSON 类型别名。

预期输出：3 条数据通过校验 2 条，打印 `Alice, 30 岁`、`Charlie, 25 岁`；JSON 递归类型序列化输出 `{"name": "Alice", "scores": [95, 87], "active": true}`。

## 适用

- 任何 Python 项目，给函数签名加类型，让 IDE 和类型检查器帮忙找 bug
- 公共 API / 库：必须加注解，`pyright --verifytypes` 检查覆盖率

## 不适用

- 纯脚本 / 一次性代码 → 加了反而啰嗦
- 运行时类型验证 → 用 `pydantic`，typing 的注解运行时被忽略

## 核心速查

```python
from typing import TypeVar, Generic, Protocol, TypeAlias, assert_type, Final

# 联合类型
def parse(value: str | int) -> int: ...

# 可空
name: str | None = None

# 泛型函数
T = TypeVar("T")
def first(items: list[T]) -> T | None: ...

# 泛型类
class Stack(Generic[T]):
    def push(self, item: T) -> None: ...

# 鸭子类型（不需要继承）
class Drawable(Protocol):
    def draw(self) -> str: ...
```
