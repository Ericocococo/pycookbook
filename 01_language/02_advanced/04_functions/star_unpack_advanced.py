"""* 与 ** 阶段 2 —— 字面量合并、仅限关键字/位置参数

Python 3.12。
运行: python star_unpack_advanced.py
（由 07_star_unpack.py 按顺序调用；也可单独运行）

演示：
  ④ 字面量合并：[*a, *b] / {**d1, **d2}
  ⑤ 仅限关键字参数（* 作分隔符）
  ⑥ 仅限位置参数（/ 作分隔符，Python 3.8+）
"""


# ---------------------------------------------------------------------------
# ④ 字面量合并：[*a, *b] / {**d1, **d2}
# ---------------------------------------------------------------------------

def demo04_merge():
    """④ 在字面量中用 * / ** 合并序列和字典"""
    print("\n④ 合并序列 / 字典")

    # 合并列表（Python 3.5+）
    a = [1, 2, 3]
    b = [4, 5, 6]
    merged_list = [*a, 0, *b]
    print(f"  [*a, 0, *b]    = {merged_list}")      # [1,2,3,0,4,5,6]

    # 合并元组
    merged_tuple = (*a, *b)
    print(f"  (*a, *b)       = {merged_tuple}")     # (1,2,3,4,5,6)

    # 合并集合
    s1, s2 = {1, 2, 3}, {3, 4, 5}
    merged_set = {*s1, *s2}
    print(f"  {{*s1, *s2}}     = {merged_set}")      # {1,2,3,4,5}

    # 合并字典（后者覆盖前者）
    d1 = {"x": 1, "y": 2}
    d2 = {"y": 99, "z": 3}
    merged_dict = {**d1, **d2}
    print(f"  {{**d1, **d2}}   = {merged_dict}")     # {'x':1,'y':99,'z':3}

    # 实用：默认配置 + 用户配置覆盖
    defaults = {"timeout": 30, "retry": 3, "verbose": False}
    user_cfg = {"timeout": 60, "verbose": True}
    config = {**defaults, **user_cfg}
    print(f"  合并配置:       {config}")


# ---------------------------------------------------------------------------
# ⑤ 仅限关键字参数（* 作分隔符）
# ---------------------------------------------------------------------------

def demo05_keyword_only():
    """⑤ * 后面的参数必须用关键字传入"""
    print("\n⑤ 仅限关键字参数")

    # * 单独出现：后面的参数只能用关键字传
    def create_user(name, age, *, role="user", active=True):
        return {"name": name, "age": age, "role": role, "active": active}

    u1 = create_user("Alice", 30)
    u2 = create_user("Bob", 25, role="admin")
    # create_user("Carol", 20, "admin")  # TypeError：role 不能按位置传
    print(f"  u1 = {u1}")
    print(f"  u2 = {u2}")

    # *args + 关键字参数：既收集位置参数，又强制后续参数用关键字
    def log(*messages, level="INFO", sep="\n"):
        header = f"[{level}]"
        print(header + " " + sep.join(messages))

    log("启动服务", "监听端口 8080")
    log("权限不足", "访问被拒绝", level="WARN", sep=" | ")


# ---------------------------------------------------------------------------
# ⑥ 仅限位置参数（/ 作分隔符，Python 3.8+）
# ---------------------------------------------------------------------------

def demo06_positional_only():
    """⑥ / 前面的参数不能用关键字传入"""
    print("\n⑥ 仅限位置参数（Python 3.8+）")

    # / 前的参数只能按位置传（内部名称对外不可见）
    def div(a, b, /):
        return a / b

    print(f"  div(10, 2)        = {div(10, 2)}")     # OK
    # div(a=10, b=2)  # TypeError

    # 组合：/ 前仅限位置，/ 后普通，* 后仅限关键字
    def full_sig(pos_only, /, normal, *, kw_only):
        return pos_only, normal, kw_only

    result = full_sig(1, 2, kw_only=3)
    print(f"  full_sig(1, 2, kw_only=3) = {result}")

    result2 = full_sig(1, normal=2, kw_only=3)
    print(f"  full_sig(1, normal=2, kw_only=3) = {result2}")

    # 实用场景：避免参数名与 **kwargs 的键冲突
    def update(obj, /, **fields):
        for k, v in fields.items():
            setattr(obj, k, v)
        return obj

    class Point:
        def __init__(self, x, y):
            self.x, self.y = x, y
        def __repr__(self):
            return f"Point({self.x}, {self.y})"

    p = Point(1, 2)
    update(p, x=10, y=20)   # obj 是位置参数，不会与 fields 冲突
    print(f"  update Point: {p}")


def main():
    demo04_merge()
    demo05_keyword_only()
    demo06_positional_only()


if __name__ == "__main__":
    main()
