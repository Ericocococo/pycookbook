"""反射 —— callable 与综合场景：接口合规性检查

Python 3.12。运行: python introspection_callable.py
入口 02_introspection.py 按原顺序调用本模块 main()。

演示：
  ⑥ callable()：判断是否可调用
  ⑦ 综合场景：运行时检查接口合规性
"""

from introspection_objects import Dog


# ---------------------------------------------------------------------------
# ⑥ callable()
# ---------------------------------------------------------------------------

def demo06_callable():
    """⑥ callable()：判断是否可调用

    callable(obj) 等价于 hasattr(obj, "__call__")。
    函数、方法、类（调用即实例化）、实现了 __call__ 的对象都返回 True。
    """
    print("\n⑥ callable()")

    class Adder:
        def __call__(self, x, y):
            return x + y

    add = Adder()

    tests = [
        ("函数 len",     len),
        ("lambda",       lambda x: x),
        ("类 Dog",       Dog),        # 类本身可调用（调用 = 实例化）
        ("实例 Dog()",   Dog("旺财")), # 普通实例不可调用
        ("Adder()",      add),         # 实现了 __call__ 的实例可调用
        ("整数 42",      42),
        ("字符串 'hi'",  "hi"),
        ("内置 print",   print),
    ]

    for label, obj in tests:
        print(f"  {label:16s}: callable={callable(obj)}")


# ---------------------------------------------------------------------------
# ⑦ 综合场景：接口合规性检查
# ---------------------------------------------------------------------------

def demo07_interface_check():
    """⑦ 综合场景：运行时检查插件接口合规性

    框架通常要求插件实现特定接口（方法名 + 签名）。
    用 hasattr + callable + isinstance 在加载时验证，
    比运行时才发现 AttributeError 友好得多。
    """
    print("\n⑦ 接口合规性检查")

    REQUIRED_METHODS = ["setup", "process", "teardown"]

    class GoodPlugin:
        def setup(self):    print("    初始化")
        def process(self, data): return data
        def teardown(self): print("    清理")

    class BadPlugin:
        def setup(self): pass
        # 缺少 process 和 teardown

    class WrongPlugin:
        setup = "not a method"  # 有这个名字，但不可调用
        def process(self, data): return data
        def teardown(self): pass

    def validate_plugin(cls):
        errors = []
        for method in REQUIRED_METHODS:
            if not hasattr(cls, method):
                errors.append(f"缺少方法: {method}")
            elif not callable(getattr(cls, method)):
                errors.append(f"{method} 不可调用")
        return errors

    for cls in [GoodPlugin, BadPlugin, WrongPlugin]:
        errors = validate_plugin(cls)
        status = "✓ 合规" if not errors else f"✗ {'; '.join(errors)}"
        print(f"  {cls.__name__:14s}: {status}")


def main():
    demo06_callable()
    demo07_interface_check()


if __name__ == "__main__":
    main()
