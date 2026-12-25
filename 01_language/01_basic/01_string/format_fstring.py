"""字符串格式化 —— f-string 基础与表达式

Python 3.12。
运行: python format_fstring.py

演示：
  ① f-string 基础（Python 3.6+，推荐）
  ② f-string 表达式与调用
"""


def demo01_fstring_basic():
    """① f-string 基础

    f"..." 字符串，花括号 {} 里写变量名或表达式，运行时求值替换。
    是目前 Python 最推荐的格式化方式：简洁、可读、速度快。
    """
    print("① f-string 基础")

    name = "Alice"
    age = 30
    score = 99.5

    print(f"  姓名: {name}")
    print(f"  年龄: {age}")
    print(f"  得分: {score}")

    # 花括号内可以是任意变量
    city = "北京"
    print(f"  {name} 住在 {city}，今年 {age} 岁")

    # 调试用 = 语法（Python 3.8+）：变量名=值，快速打印
    x = 42
    print(f"  {x = }")          # 输出 x = 42，调试时很方便
    print(f"  {name = }")       # 输出 name = 'Alice'


def demo02_fstring_expr():
    """② f-string 里可以写任意表达式

    花括号里不只是变量，可以是计算、调用、条件、推导式等。
    """
    print("\n② f-string 表达式")

    a, b = 3, 4

    # 计算
    print(f"  {a} + {b} = {a + b}")
    print(f"  {a} * {b} = {a * b}")

    # 调用方法
    s = "hello world"
    print(f"  大写: {s.upper()}")
    print(f"  长度: {len(s)}")

    # 三元表达式
    score = 75
    print(f"  成绩: {score}，{'及格' if score >= 60 else '不及格'}")

    # 嵌套引号（用不同引号区分）
    data = {"name": "Bob"}
    print(f"  字典取值: {data['name']}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_fstring_basic()
    demo02_fstring_expr()


if __name__ == "__main__":
    main()
