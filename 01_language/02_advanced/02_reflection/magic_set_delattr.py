"""反射 —— __setattr__ / __delattr__：拦截属性赋值与删除

Python 3.12。运行: python magic_set_delattr.py
入口 03_magic_attrs.py 按原顺序调用本模块 main()。

关键区别：
  __setattr__        每次属性赋值都触发
  __delattr__        每次 del obj.attr 都触发

演示：
  ③ __setattr__：拦截赋值（类型校验 / 只读保护）
  ④ __delattr__：拦截删除
"""


# ---------------------------------------------------------------------------
# ③ __setattr__：拦截赋值
# ---------------------------------------------------------------------------

def demo03_setattr_hook():
    """③ __setattr__：拦截所有属性赋值

    每次 obj.name = value 都会触发，包括 __init__ 里的 self.x = ...
    所以在 __setattr__ 里不能直接 self.x = value（无限递归），
    必须用 object.__setattr__(self, name, value) 或 self.__dict__[name] = value。

    用途：类型校验、值范围检查、只读属性保护。
    """
    print("\n③ __setattr__ 拦截赋值")

    class TypedPoint:
        """只接受数字坐标的点，拦截非数字赋值"""
        def __init__(self, x, y):
            self.x = x    # 会触发 __setattr__
            self.y = y

        def __setattr__(self, name, value):
            if name in ("x", "y") and not isinstance(value, (int, float)):
                raise TypeError(f"{name} 必须是数字，收到 {type(value).__name__!r}")
            # 正确写法：调用 object 的实现，避免递归
            object.__setattr__(self, name, value)

    p = TypedPoint(1, 2)
    print("  p.x, p.y:", p.x, p.y)

    p.x = 3.14   # 合法
    print("  修改后 p.x:", p.x)

    try:
        p.x = "hello"   # 非法
    except TypeError as e:
        print("  非法赋值:", e)


# ---------------------------------------------------------------------------
# ④ __delattr__：拦截删除
# ---------------------------------------------------------------------------

def demo04_delattr_hook():
    """④ __delattr__：拦截 del obj.attr

    拦截删除操作，常用于：
      - 防止删除关键属性（只读保护）
      - 删除时做清理工作（资源释放）
    """
    print("\n④ __delattr__ 拦截删除")

    class Protected:
        READONLY = frozenset({"id", "created_at"})

        def __init__(self, id_):
            self.id = id_
            self.created_at = "2024-01-01"
            self.tag = "可删除"

        def __delattr__(self, name):
            if name in self.READONLY:
                raise AttributeError(f"{name!r} 是只读属性，不允许删除")
            print(f"    删除属性: {name!r}")
            object.__delattr__(self, name)

    obj = Protected(42)

    del obj.tag          # 合法
    print("  删除 tag 成功")

    try:
        del obj.id       # 受保护
    except AttributeError as e:
        print("  删除 id 失败:", e)


def main():
    demo03_setattr_hook()
    demo04_delattr_hook()


if __name__ == "__main__":
    main()
