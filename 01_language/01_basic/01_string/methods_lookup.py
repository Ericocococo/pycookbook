"""字符串方法 —— 查找 / 替换 / 分割合并

Python 3.12。
运行: python methods_lookup.py

演示：
  ① 查找：find / index / count / in
  ② 替换：replace / translate
  ③ 分割与合并：split / rsplit / splitlines / join
"""


def demo01_find():
    """① 查找

    find(sub)       返回第一次出现的索引，找不到返回 -1
    index(sub)      同 find，但找不到抛 ValueError
    rfind / rindex  从右往左找
    count(sub)      统计出现次数
    in              最简洁的"是否包含"判断
    """
    print("① 查找")

    s = "hello world, hello python"

    # in / not in：最常用
    print("  'hello' in s:", "hello" in s)       # True
    print("  'java' in s:", "java" in s)          # False

    # find：找到返回索引，找不到返回 -1
    print("  find('hello'):", s.find("hello"))    # 0（第一次）
    print("  rfind('hello'):", s.rfind("hello"))  # 13（最后一次）
    print("  find('java'):", s.find("java"))      # -1

    # index：找不到抛异常
    try:
        s.index("java")
    except ValueError as e:
        print("  index 找不到:", e)

    # count：统计次数
    print("  count('hello'):", s.count("hello"))  # 2
    print("  count('l'):", s.count("l"))          # 5

    # 指定搜索范围
    print("  find('hello', 5):", s.find("hello", 5))   # 从索引5开始找，返回13


def demo02_replace():
    """② 替换

    replace(old, new)        把所有 old 替换成 new
    replace(old, new, count) 最多替换 count 次
    translate(table)         按字符映射表批量替换（比循环快）
    """
    print("\n② 替换")

    s = "hello world, hello python"

    # replace：替换所有
    print("  replace all:", s.replace("hello", "hi"))

    # replace：只替换第一个
    print("  replace 1次:", s.replace("hello", "hi", 1))

    # translate：字符级别替换，适合批量字符映射
    # str.maketrans 创建映射表
    table = str.maketrans(
        "aeiou",   # 这些字符
        "AEIOU",   # 替换成这些
    )
    print("  translate 元音大写:", "hello world".translate(table))

    # translate 还可以删除字符（第三个参数）
    table2 = str.maketrans("", "", "aeiou")   # 删除所有元音
    print("  translate 删除元音:", "hello world".translate(table2))


def demo03_split():
    """③ 分割与合并

    split(sep)       按分隔符分割，返回列表
    split(sep, n)    最多分割 n 次
    rsplit           从右往左分割
    splitlines()     按换行符分割（\\n \\r\\n 都识别）
    join(iterable)   用字符串连接可迭代对象
    """
    print("\n③ 分割与合并")

    # split：最常用
    csv = "Alice,Bob,Charlie,Dave"
    print("  split(','):", csv.split(","))

    # split 不传参：按空白符分割，自动去掉多余空格
    s = "  hello   world   python  "
    print("  split():", s.split())             # ['hello', 'world', 'python']

    # 限制分割次数
    path = "2026/07/06/news"
    print("  split('/', 2):", path.split("/", 2))   # ['2026', '07', '06/news']

    # rsplit：从右往左分割
    print("  rsplit('/', 1):", path.rsplit("/", 1))  # ['2026/07/06', 'news']

    # splitlines：按换行分割
    text = "第一行\n第二行\r\n第三行"
    print("  splitlines:", text.splitlines())

    # join：合并列表
    words = ["hello", "world", "python"]
    print("  join(' '):", " ".join(words))
    print("  join(','):", ",".join(words))
    print("  join('\\n'):")
    print("   ", "\n  ".join(words))


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_find()
    demo02_replace()
    demo03_split()


if __name__ == "__main__":
    main()
