# 对象表示与标识

| 文件 | 内容 |
|------|------|
| [01_repr_str.py](01_repr_str.py) | 入口 · `repr` vs `str` / `ascii` / `__repr__` / `__str__` / f-string `!r` |
| [repr_basics.py](repr_basics.py) | 阶段模块（可单独运行）· `repr` vs `str` / `ascii` / 自定义 `__str__` 与 `__repr__` |
| [repr_debug.py](repr_debug.py) | 阶段模块（可单独运行）· f-string `!s` / `!r` / `!a` / `repr` 调试价值 |
| [02_print.py](02_print.py) | 入口 · `print` 完整参数：`sep` / `end` / `file` / `flush` / 进度条 |
| [print_params.py](print_params.py) | 阶段模块（可单独运行）· `print` 参数：`sep` / `end` / `file` |
| [print_flush.py](print_flush.py) | 阶段模块（可单独运行）· `print` 参数：`flush` / 实际场景 |
| [03_pprint.py](03_pprint.py) | `pprint`：嵌套结构漂亮打印 / `width` / `depth` / `pformat` |
| [04_id_hash.py](04_id_hash.py) | 入口 · `id` / `is` vs `==` / `hash` / `__hash__` / 小整数缓存陷阱 |
| [id_hash_basics.py](id_hash_basics.py) | 阶段模块（可单独运行）· `id` / `is` vs `==` / `hash` |
| [id_hash_custom_intern.py](id_hash_custom_intern.py) | 阶段模块（可单独运行）· 自定义 `__hash__` / `__eq__` / 小整数缓存与驻留 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
# 入口：按顺序运行全部 demo
python 01_repr_str.py
python 02_print.py
python 03_pprint.py
python 04_id_hash.py

# 阶段模块：可单独运行，按学习顺序
python repr_basics.py
python repr_debug.py
python print_params.py
python print_flush.py
python id_hash_basics.py
python id_hash_custom_intern.py
```

### repr_basics.py

运行：`python repr_basics.py`

内容：对象表示 ①–③ —— `str` vs `repr` 区别、`ascii()` 转义、自定义类 `__str__` / `__repr__`（含只实现 `__repr__` 的回退）。

预期输出：8 类值的 `str()` / `repr()` 对照表，换行符在 `str` 中生效、在 `repr` 中显示为 `\n`；中文 / emoji 的 `repr` 与 `ascii` 对比（如 `'你好'` 变为 `'\u4f60\u597d'`）；`str(p)` 为 `(3, 4)`、`repr(p)` 为 `Point(x=3, y=4)`、列表用 `repr` 展示元素、只有 `__repr__` 时 `str` 回退到它。

### repr_debug.py

运行：`python repr_debug.py`

内容：对象表示 ④–⑤ —— f-string 转换符 `!s` / `!r` / `!a`，以及用 `repr` 暴露空格、换行、Unicode、`None` 与空字符串的差异。

预期输出：默认与 `!s` 输出相同、`!r` 显示带引号和 `\n`、`!a` 显示 `\u4f60\u597d`；`a == b: False` 可通过 `repr` 看出末尾空格；`None` / `""` / `"0"` / `0` / `False` 的 `repr` 与 `bool` 对照。

### print_params.py

运行：`python print_params.py`

内容：`print` 参数 ①–③ —— `sep` 自定义分隔符（含 `*parts` 展开）、`end` 控制结尾、`file` 输出到 stderr / 文件 / `StringIO`。

预期输出：不同 `sep` 的拼接结果（`a,b,c`、`a|b|c`、`abc`、每个占一行）、日期 `2026-7-6`、路径 `home/user/documents`；不换行拼接与 `苹果 | 香蕉 | 橙子 |`；stderr 出现 `这是错误信息`、临时文件三行内容的 `repr`、`StringIO` 捕获结果。

### print_flush.py

运行：`python print_flush.py`

内容：`print` 参数 ④–⑤ —— `flush=True` 实时输出、进度条与表格、stdout / stderr 分流。

预期输出：约 0.5 秒逐步打印 `1/5` 到 `5/5`；约 0.55 秒刷新的 `[██████████] 100%` 进度条（`\r` 回到行首覆盖）、表头与三行表格；`处理数据: [1, 2, 3]` 在 stdout，`警告: 数据为空` 在 stderr。

### id_hash_basics.py

运行：`python id_hash_basics.py`

内容：对象标识与哈希 ①–③ —— `id()` 与对象共享、`is` vs `==`、`hash()` 可哈希 / 不可哈希类型及相等值哈希一致。

预期输出：`a` / `b` 的 `id` 相同、`c` 不同（数值每次运行变化），修改 `a` 后 `b` 同步为 `[1, 2, 3, 4]`；`a == b: True`、`a is b: False`、`x is None: True` 与布尔单例判断；6 种可哈希值哈希、3 种不可哈希类型抛 `TypeError`、`hash(1) == hash(1.0) == hash(True)` 为 `True`（字符串哈希值每次运行变化）。

### id_hash_custom_intern.py

运行：`python id_hash_custom_intern.py`

内容：对象标识与哈希 ④–⑤ —— 自定义 `__eq__` / `__hash__` 后放进 `set` / `dict`；小整数缓存与字符串驻留陷阱。

预期输出：`p1 == p2: True`、`p1 is p2: False`、哈希相同，`set` 只保留一个相同元素，用 `p2` 查到 `p1` 的字典值；`100 is 100` 为 `True`、`1000 is 1000` 本机输出 `True`（代码注释预期 `False`，结果依赖常量复用等实现细节，不应依赖）、`'hello'` 驻留为 `True`、含空格字符串本机输出 `True`（代码注释说明可能变化）；结论用 `==` 比较。

## 核心概念

| 术语 | 含义 |
|------|------|
| `str(obj)` | 给人看的字符串，友好可读 |
| `repr(obj)` | 给开发者看的字符串，精确，通常可 `eval` 还原 |
| `id(obj)` | 对象唯一标识（CPython 里是内存地址） |
| `is` | 比较身份（id 是否相同），只用于 `None` / 单例 |
| `==` | 比较值（调用 `__eq__`），日常比较用这个 |
| `hash(obj)` | 哈希值，决定对象能否放进 `set` / `dict` |

## 核心速查

```python
# repr vs str
repr("hello\nworld")   # "'hello\\nworld'"  — 换行显示为 \n
str("hello\nworld")    # 'hello\nworld'     — 换行真的换行

# f-string 调试利器
x = "hello\nworld"
f"{x!r}"    # "'hello\\nworld'"  — 等价于 repr(x)

# print 参数
print("a", "b", "c", sep=",")    # a,b,c
print("进度", end="\r")           # 不换行，回到行首（进度条）
print("错误", file=sys.stderr)    # 打印到 stderr

# is vs ==
x is None       # ✓ 判断 None 用 is
x == "hello"    # ✓ 判断值用 ==

# hash
hash("hello")   # 可哈希，能放进 set/dict
hash([1,2,3])   # TypeError：list 不可哈希
```
