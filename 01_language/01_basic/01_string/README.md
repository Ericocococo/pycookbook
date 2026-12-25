# 字符串（str）

| 文件 | 内容 |
|------|------|
| [01_create.py](01_create.py) | 入口 · 创建方式：引号 / 三引号 / raw / 转义字符 / bytes |
| [create_literals.py](create_literals.py) | 阶段模块（可单独运行）· 创建：引号 / 转义 / raw |
| [create_concat_bytes.py](create_concat_bytes.py) | 阶段模块（可单独运行）· 创建：拼接与重复 / bytes |
| [02_format.py](02_format.py) | 入口 · 格式化：f-string / format / 对齐 / 数字格式 / 日期 |
| [format_fstring.py](format_fstring.py) | 阶段模块（可单独运行）· 格式化：f-string 基础与表达式 |
| [format_spec.py](format_spec.py) | 阶段模块（可单独运行）· 格式化：数字格式 / 对齐填充 / 日期 |
| [format_legacy.py](format_legacy.py) | 阶段模块（可单独运行）· 格式化：str.format() / % 格式化 |
| [03_methods.py](03_methods.py) | 入口 · 常用方法：查找 / 替换 / 分割 / 大小写 / 去空白 / 判断 |
| [methods_lookup.py](methods_lookup.py) | 阶段模块（可单独运行）· 方法：查找 / 替换 / 分割合并 |
| [methods_transform.py](methods_transform.py) | 阶段模块（可单独运行）· 方法：大小写 / 去空白 / 判断 |
| [methods_padding.py](methods_padding.py) | 阶段模块（可单独运行）· 方法：填充对齐 / partition |
| [04_slice.py](04_slice.py) | 入口 · 索引与切片：正负索引 / 切片 / 步长 / 反转 |
| [slice_basics.py](slice_basics.py) | 阶段模块（可单独运行）· 切片：索引 / 基础切片 / 步长 |
| [slice_usage.py](slice_usage.py) | 阶段模块（可单独运行）· 切片：常用技巧 / 不可变特性 |
| [05_encode.py](05_encode.py) | 入口 · 编码：str/bytes 互转 / encode / decode / 乱码原因 |
| [encode_basics.py](encode_basics.py) | 阶段模块（可单独运行）· 编码：基础 / 常见编码 / errors 参数 |
| [encode_practical.py](encode_practical.py) | 阶段模块（可单独运行）· 编码：乱码排查 / 实际场景 |

## 运行

Python 3.12，只用标准库。在本目录执行：

```bash
# 入口：按顺序运行全部 demo
python 01_create.py
python 02_format.py
python 03_methods.py
python 04_slice.py
python 05_encode.py

# 阶段模块：可单独运行，按学习顺序
python create_literals.py
python create_concat_bytes.py
python format_fstring.py
python format_spec.py
python format_legacy.py
python methods_lookup.py
python methods_transform.py
python methods_padding.py
python slice_basics.py
python slice_usage.py
python encode_basics.py
python encode_practical.py
```

### create_literals.py

运行：`python create_literals.py`

内容：创建方式 ①–③ —— 单引号 / 双引号 / 三引号、转义字符、raw 字符串。

预期输出：`单引号 == 双引号: True` 与多行文本示例；`\n` / `\t` / `\\` / `\u4e2d\u6587` 的转义效果；普通字符串 `repr` 把 `\n` `\t` 变成控制字符，raw 字符串原样保留，正则匹配 `123-4567`。

### create_concat_bytes.py

运行：`python create_concat_bytes.py`

内容：创建方式 ④–⑤ —— `+` / 字面量相邻 / `*` / `join` 拼接与重复，`bytes` 字面量与 encode/decode。

预期输出：各拼接结果、`hahaha`、20 个 `-`；`b'hello'` 类型为 `bytes`、长度 5、首字节 104；`"你好"` 编码成 6 个 UTF-8 字节并解码回原字符串。

### format_fstring.py

运行：`python format_fstring.py`

内容：格式化 ①–② —— f-string 变量插值、调试 `=` 语法、表达式 / 方法调用 / 三元表达式 / 字典取值。

预期输出：姓名、年龄、得分与 `x = 42`、`name = 'Alice'`；`3 + 4 = 7`、`大写: HELLO WORLD`、`成绩: 75，及格`、`字典取值: Bob`。

### format_spec.py

运行：`python format_spec.py`

内容：格式化 ③–⑤ —— 数字格式说明符（宽度 / 精度 / 千分位 / 百分比 / 进制）、对齐填充、日期时间格式化。

预期输出：`1,234,567.89`、`1.23e+06`、`75.6%`、255 的十进制 / 二 / 八 / 十六进制；表格左对齐与右对齐、标题居中填充、`第 01 条`；当前日期时间、日期、时间与英文星期（随时间变化）。

### format_legacy.py

运行：`python format_legacy.py`

内容：格式化 ⑥–⑦ —— `str.format()` 位置 / 索引 / 命名占位符，`%` 格式化与 `logging` 示例。

预期输出：`2026年7月6日`、`苹果 和 香蕉，再说一遍 苹果`、`3.14`、`     right`；`Alice 得了 99.5 分`、`整数: 255，十六进制: ff`；stderr 出现 `DEBUG:root:用户 Alice 登录`。

### methods_lookup.py

运行：`python methods_lookup.py`

内容：常用方法 ①–③ —— 查找（`in` / `find` / `rfind` / `index` / `count`）、替换（`replace` / `translate` / `maketrans`）、分割合并（`split` / `rsplit` / `splitlines` / `join`）。

预期输出：`find('hello'): 0`、`rfind('hello'): 13`、`find('java'): -1`、`index` 找不到时的 `ValueError` 信息、`count('l'): 5`；`replace` 全部替换 / 只替换 1 次、元音大写 / 删除元音；`split(',')` 列表、`split('/', 2)` 为 `['2026', '07', '06/news']`、`rsplit('/', 1)`、`splitlines` 三行、三种 `join` 结果。

### methods_transform.py

运行：`python methods_transform.py`

内容：常用方法 ④–⑥ —— 大小写转换（含 `casefold`）、去空白与指定字符集、判断方法（`startswith` / `endswith` / `isdigit` 等）。

预期输出：`upper` / `lower` / `title` / `capitalize` / `swapcase` 结果，`'ß'.casefold()` 为 `ss`；`strip` / `lstrip` / `rstrip` 的 `repr` 结果、`strip('xyz')` 为 `_hello_`；`photo.jpg` 判为图片，7 个测试串的 `isdigit` / `isalpha` / `isalnum` / `isspace` 真值表。

### methods_padding.py

运行：`python methods_padding.py`

内容：常用方法 ⑦–⑧ —— 填充对齐（`center` / `ljust` / `rjust` / `zfill`）、`partition` / `rpartition` 切三段。

预期输出：`hello` 居中 / 左 / 右对齐与 `*` `-` 填充结果、`0001` / `0010` / `0100`；`partition(':')` 与 `rpartition(':')` 三元组、找不到分隔符时返回 `('hello', '', '')`、`不含 '=' → 'no-equal-sign'` 分支、`key=value` 解析与 URL 协议解析结果。

### slice_basics.py

运行：`python slice_basics.py`

内容：索引与切片 ①–③ —— 正负索引与越界异常、`[start:stop]` 基础切片（省略端点 / 负索引 / 越界截断）、`[start:stop:step]` 步长与负步长。

预期输出：`s[0]: h`、`s[-1]: o`、越界 `IndexError` 信息、`['h', 'e', 'l', 'l', 'o']`；`hello` / `world` 各种切片；`02468`、`0369`、`9876543210`、`97531` 等步长结果。

### slice_usage.py

运行：`python slice_usage.py`

内容：索引与切片 ④–⑤ —— 反转 / 取前 N / 取后 N / 去头去尾 / 回文 / 隔位取样，以及字符串不可变（赋值报错、`list` + `join` 修改、`id` 对比）。

预期输出：反转 `dlrow olleh`、回文 `True`、字母 `abcde` / 数字 `12345`；赋值抛 `TypeError`、修改得到 `Hello` 与 `HellO`、`是同一个对象: False`（`id` 数值每次运行不同）。

### encode_basics.py

运行：`python encode_basics.py`

内容：编码与解码 ①–③ —— `encode` / `decode` 基础与默认 UTF-8、utf-8 / gbk / ascii / utf-16 对比、`errors` 参数。

预期输出：`hello, 世界` 编码后 13 字节、解码还原 `True`、默认编码一致；utf-8 与 gbk 字节串、ascii 编码失败信息；`ignore` / `replace` / `xmlcharrefreplace` / `backslashreplace` 结果，坏字节解码的两种处理结果。

### encode_practical.py

运行：`python encode_practical.py`

内容：编码与解码 ④–⑤ —— 乱码原因（用错编码解码）与排查流程，文件读写编码 / 网络 JSON 字节解码 / hex 与 bytes 互转。

预期输出：gbk 字节误用 utf-8 解码报 `UnicodeDecodeError`、误用 latin-1 得到乱码 `repr`、用 gbk 正确还原；文件读写 `'你好，世界'`、网络数据 `{'name': '中文'}`、`deadbeef` 与 bytes 双向还原 `True`。

## 核心概念

| 术语 | 含义 |
|------|------|
| **不可变（immutable）** | 字符串创建后不能原地修改，所有"修改"操作都返回新字符串 |
| **Unicode** | Python 3 的 str 是 Unicode 字符串，一个汉字 = 一个字符 |
| **bytes** | 字节串，存储二进制数据，与 str 通过 encode/decode 互转 |
| **f-string** | `f"..."` 格式，花括号内可写任意 Python 表达式，Python 3.6+ |

## 核心速查

```python
s = "hello, 世界"

# 长度（字符数，不是字节数）
len(s)                      # 9

# f-string 格式化
name, score = "Alice", 99.5
f"{name} 得了 {score:.1f} 分"  # 'Alice 得了 99.5 分'

# 常用方法
s.upper()                   # 'HELLO, 世界'
s.replace("hello", "hi")    # 'hi, 世界'
"a,b,c".split(",")          # ['a', 'b', 'c']
"  hi  ".strip()            # 'hi'
s.startswith("hello")       # True

# 切片
s[0]      # 'h'
s[-1]     # '界'
s[0:5]    # 'hello'
s[::-1]   # 反转

# 编码
s.encode("utf-8")           # bytes
b'\xe4\xb8\x96'.decode("utf-8")  # str
```
