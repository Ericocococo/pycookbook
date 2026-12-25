"""反射 —— type / isinstance / issubclass：类型与继承关系判断

Python 3.12。运行: python introspection_types.py
入口 02_introspection.py 按原顺序调用本模块 main()。

演示：
  ③ type()：获取精确类型
  ④ isinstance()：类型判断（推荐方式，支持继承和联合类型）
  ⑤ issubclass()：检查类继承关系
"""

from introspection_objects import Animal, Dog


# ---------------------------------------------------------------------------
# ③ type()
# ---------------------------------------------------------------------------

def demo03_type():
    """③ type()：获取精确类型

    type(obj) 返回 obj 的类型，等价于 obj.__class__。
    与 isinstance 的区别：type 不认继承，isinstance 认。

    type 还有三参数用法：type(name, bases, dict) 动态创建类（元类编程）。
    """
    print("\n③ type()")

    dog = Dog("旺财")
    print("  type(dog):", type(dog))                 # <class '__main__.Dog'>
    print("  type(dog) is Dog:", type(dog) is Dog)   # True
    print("  type(dog) is Animal:", type(dog) is Animal)   # False！

    # 对比 isinstance（推荐用 isinstance 做类型判断）
    print("  isinstance(dog, Dog):", isinstance(dog, Dog))       # True
    print("  isinstance(dog, Animal):", isinstance(dog, Animal)) # True（认继承）

    # type 的常见合法用途：精确匹配类型（不想接受子类）
    values = [1, True, 1.0]   # True 是 bool，bool 是 int 的子类
    for v in values:
        print(f"  {v!r}: type={type(v).__name__}, isinstance(int)={isinstance(v, int)}, type is int={type(v) is int}")


# ---------------------------------------------------------------------------
# ④ isinstance()
# ---------------------------------------------------------------------------

def demo04_isinstance():
    """④ isinstance()：类型判断的推荐方式

    isinstance(obj, cls_or_tuple) 支持：
      - 单个类：isinstance(x, int)
      - 类的元组：isinstance(x, (int, float))  ← 检查是否是其中任意一种
      - 抽象基类（ABC）：isinstance(x, Iterable)
      - Python 3.10+ 联合类型：isinstance(x, int | float)

    永远用 isinstance，不要用 type(x) == SomeType（不支持继承）。
    """
    print("\n④ isinstance()")

    dog = Dog("旺财")

    # 支持继承
    print("  dog 是 Dog:", isinstance(dog, Dog))
    print("  dog 是 Animal:", isinstance(dog, Animal))
    print("  dog 是 object:", isinstance(dog, object))   # 所有类都是 object 子类

    # 元组：一次检查多个类型（常用于数值兼容处理）
    for val in [1, 1.5, "hi", True, None]:
        is_num = isinstance(val, (int, float))
        print(f"  {val!r:6} 是数字类型: {is_num}")

    # 抽象基类：检查协议而非具体类型（更 duck-typing）
    from collections.abc import Iterable, Callable, Mapping
    for obj in [[1, 2], "abc", 42, {}, len]:
        print(f"  {type(obj).__name__:8s}  Iterable={isinstance(obj, Iterable)}  "
              f"Callable={isinstance(obj, Callable)}  Mapping={isinstance(obj, Mapping)}")


# ---------------------------------------------------------------------------
# ⑤ issubclass()
# ---------------------------------------------------------------------------

def demo05_issubclass():
    """⑤ issubclass()：类继承关系检查

    issubclass(cls, parent) 检查 cls 是否是 parent 的子类（含自身）。
    用于检查"类"而不是"实例"。
    """
    print("\n⑤ issubclass()")

    print("  Dog 是 Animal 的子类:", issubclass(Dog, Animal))
    print("  Animal 是 Dog 的子类:", issubclass(Animal, Dog))   # False
    print("  Dog 是自身的子类:", issubclass(Dog, Dog))           # True（定义如此）
    print("  Dog 是 object 的子类:", issubclass(Dog, object))   # True

    # 同样支持元组
    from collections.abc import Iterable, Sized
    print("  list 是 Iterable:", issubclass(list, Iterable))
    print("  list 是 Sized:", issubclass(list, Sized))

    # 常见用法：插件系统验证插件继承了基类
    class Plugin:
        def run(self): ...

    class MyPlugin(Plugin):
        def run(self): return "done"

    candidate = MyPlugin
    if issubclass(candidate, Plugin) and candidate is not Plugin:
        print("  MyPlugin 是合法插件")


def main():
    demo03_type()
    demo04_isinstance()
    demo05_issubclass()


if __name__ == "__main__":
    main()
