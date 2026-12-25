"""* 与 ** 阶段 1 —— 收集参数、调用解包与赋值解包

Python 3.12。
运行: python star_unpack_basics.py
（由 07_star_unpack.py 按顺序调用；也可单独运行）

演示：
  ① 函数定义：*args / **kwargs 收集参数
  ② 函数调用：* / ** 解包参数
  ③ 赋值解包：*rest 捕获剩余元素
"""


# ---------------------------------------------------------------------------
# ① 函数定义：*args / **kwargs 收集参数
# ---------------------------------------------------------------------------

def demo01_collect():
    """① 定义侧：收集多余的位置参数和关键字参数"""
    print("① 收集参数（定义侧）")

    def show(*args, **kwargs):
        print(f"  args   = {args}")    # tuple
        print(f"  kwargs = {kwargs}")  # dict

    show(1, 2, 3, a=4, b=5)
    # args   = (1, 2, 3)
    # kwargs = {'a': 4, 'b': 5}

    # 只收集部分
    def greet(name, *titles, **options):
        print(f"  name={name!r}, titles={titles}, options={options}")

    greet("Alice", "Dr", "Prof", lang="zh", formal=True)
    # name='Alice', titles=('Dr', 'Prof'), options={'lang': 'zh', 'formal': True}

    # 典型场景：透传所有参数
    def wrapper(*args, **kwargs):
        print(f"  wrapper 拦截: args={args}, kwargs={kwargs}")
        return show(*args, **kwargs)   # 原封不动传给下一层

    wrapper(10, 20, x=30)


# ---------------------------------------------------------------------------
# ② 函数调用：* / ** 解包参数
# ---------------------------------------------------------------------------

def demo02_unpack_call():
    """② 调用侧：把序列/字典展开为独立参数"""
    print("\n② 解包参数（调用侧）")

    def add(x, y, z):
        return x + y + z

    nums = [1, 2, 3]
    print(f"  add(*[1,2,3])           = {add(*nums)}")      # 等价 add(1,2,3)

    info = {"x": 10, "y": 20, "z": 30}
    print(f"  add(**{{x:10,y:20,z:30}}) = {add(**info)}")   # 等价 add(x=10,y=20,z=30)

    # 混合使用
    def func(a, b, c, d):
        return a, b, c, d

    result = func(1, *[2, 3], **{"d": 4})
    print(f"  func(1, *[2,3], **{{d:4}}) = {result}")

    # 解包到 print（常用技巧）
    rows = [(1, "Alice"), (2, "Bob"), (3, "Carol")]
    for row in rows:
        print(f"  id={row[0]}, name={row[1]}")

    # 用 * 解包更简洁
    def show_row(id, name):
        print(f"  id={id}, name={name}")

    for row in rows:
        show_row(*row)


# ---------------------------------------------------------------------------
# ③ 赋值解包：*rest 捕获剩余元素
# ---------------------------------------------------------------------------

def demo03_unpack_assign():
    """③ 赋值侧：* 捕获剩余元素，结果是 list"""
    print("\n③ 赋值解包")

    seq = [1, 2, 3, 4, 5]

    first, *rest = seq
    print(f"  first={first}, rest={rest}")          # 1, [2,3,4,5]

    *init, last = seq
    print(f"  init={init}, last={last}")            # [1,2,3,4], 5

    a, *mid, b = seq
    print(f"  a={a}, mid={mid}, b={b}")             # 1, [2,3,4], 5

    # 忽略中间段
    head, *_, tail = "ABCDE"
    print(f"  head={head!r}, tail={tail!r}")        # 'A', 'E'

    # 嵌套解包
    (x, y), *others = (1, 2), 3, 4
    print(f"  x={x}, y={y}, others={others}")       # 1, 2, [3, 4]

    # 交换变量（不需要临时变量）
    p, q = 10, 20
    p, q = q, p
    print(f"  swap: p={p}, q={q}")                  # 20, 10


def main():
    demo01_collect()
    demo02_unpack_call()
    demo03_unpack_assign()


if __name__ == "__main__":
    main()
