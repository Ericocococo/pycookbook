"""反射 —— vars / dir：查看对象的属性字典与可用名称

Python 3.12。运行: python introspection_objects.py
入口 02_introspection.py 按原顺序调用本模块 main()。

演示：
  ① vars()：看实例属性字典（__dict__）
  ② dir()：探索对象所有名称（含继承链）
"""


class Animal:
    kingdom = "动物界"   # 类属性

    def __init__(self, name, sound):
        self.name = name    # 实例属性
        self.sound = sound

    def speak(self):
        return f"{self.name} 说 {self.sound}"


class Dog(Animal):
    def __init__(self, name):
        super().__init__(name, "汪")
        self.tricks = []

    def learn(self, trick):
        self.tricks.append(trick)


# 类定义在阶段模块内，固定模块名使 type(dog) / vars(dog) 仍显示入口脚本的 __main__
Animal.__module__ = "__main__"
Dog.__module__ = "__main__"


# ---------------------------------------------------------------------------
# ① vars()
# ---------------------------------------------------------------------------

def demo01_vars():
    """① vars()：实例属性字典

    vars(obj) 返回 obj.__dict__，只包含"这个实例自己的属性"，
    不含类属性、继承来的属性、内置方法。

    直接修改 vars() 返回的 dict 等价于 setattr（同一个对象）。
    """
    print("① vars()")

    dog = Dog("旺财")
    dog.learn("握手")

    print("  vars(dog):", vars(dog))    # {'name': '旺财', 'sound': '汪', 'tricks': ['握手']}

    # vars() 返回的就是 __dict__ 本身（同一个对象）
    print("  是同一个对象:", vars(dog) is dog.__dict__)

    # 类的 vars() 包含类体里定义的所有东西（方法、类属性）
    cls_vars = vars(Dog)
    print("  Dog 类里定义的名称:", [k for k in cls_vars if not k.startswith("__")])

    # vars() 不带参数 = 当前局部作用域（等同于 locals()）
    x = 1
    y = 2
    print("  局部 vars():", {k: v for k, v in vars().items() if not k.startswith("_")})


# ---------------------------------------------------------------------------
# ② dir()
# ---------------------------------------------------------------------------

def demo02_dir():
    """② dir()：探索对象所有可用名称

    dir(obj) 收集 obj 自身 + 所有父类中的属性/方法名，排序去重。
    返回字符串列表，是交互式探索的利器。

    dir 的规则：
      - 实例：实例 __dict__ + 类 __dict__ + 父类 __dict__（MRO 顺序）
      - 类：类 __dict__ + 父类 __dict__
      - 模块：模块里所有名称

    注意：dir 可以被 __dir__ 魔法方法重写，不保证完整性。
    """
    print("\n② dir()")

    dog = Dog("旺财")

    all_names = dir(dog)
    print("  dir(dog) 总数:", len(all_names))

    # 过滤掉双下划线的内置名称，看用户定义的
    user_attrs = [n for n in all_names if not n.startswith("_")]
    print("  用户定义属性:", user_attrs)

    # 常见用法：找出所有可调用方法
    methods = [n for n in dir(dog) if callable(getattr(dog, n)) and not n.startswith("_")]
    print("  可调用方法:", methods)

    # dir 不带参数 = 当前作用域的名称（和 vars() 类似但返回键列表）
    loc_dir = [n for n in dir() if not n.startswith("_")]
    print("  局部 dir():", loc_dir)


def main():
    demo01_vars()
    demo02_dir()


if __name__ == "__main__":
    main()
