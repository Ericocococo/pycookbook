"""反射 —— __getattr__ / __getattribute__：控制属性读取

Python 3.12。运行: python magic_getattr.py
入口 03_magic_attrs.py 按原顺序调用本模块 main()。

关键区别：
  __getattr__        仅在"找不到属性"时触发（兜底钩子）
  __getattribute__   每次属性访问都触发（必须小心无限递归）

演示：
  ① __getattr__：懒加载 / 属性代理
  ② __getattr__ vs __getattribute__：触发时机对比
"""


# ---------------------------------------------------------------------------
# ① __getattr__：兜底钩子
# ---------------------------------------------------------------------------

def demo01_getattr_hook():
    """① __getattr__：找不到属性时的兜底

    查找顺序（简化版）：
      1. 实例 __dict__
      2. 类 __dict__ 及其 MRO
      3. 以上都找不到 → 调用 __getattr__
      4. __getattr__ 也没有或抛 AttributeError → 报错

    用途：懒计算属性、属性名模糊匹配、代理转发。
    """
    print("① __getattr__ 兜底钩子")

    class LazyConfig:
        def __init__(self):
            self._data = {"host": "localhost", "port": 5432}

        def __getattr__(self, name):
            # 只在找不到属性时才来这里
            if name in self._data:
                return self._data[name]
            raise AttributeError(f"没有配置项: {name!r}")

    cfg = LazyConfig()
    print("  cfg.host:", cfg.host)       # 触发 __getattr__
    print("  cfg.port:", cfg.port)       # 触发 __getattr__
    print("  cfg._data 直接访问:", cfg._data)   # 不触发（在 __dict__ 里能找到）

    try:
        _ = cfg.timeout
    except AttributeError as e:
        print("  不存在的配置:", e)


# ---------------------------------------------------------------------------
# ② __getattr__ vs __getattribute__ 触发时机
# ---------------------------------------------------------------------------

def demo02_getattr_vs_getattribute():
    """② __getattr__ vs __getattribute__ 对比

    __getattribute__ 是"属性访问协议"的实际执行者，
    每次 obj.anything 都会经过它，包括 obj.__dict__、obj.__class__。

    在 __getattribute__ 里访问 self.xxx 会再次触发自身 → 无限递归！
    正确做法：用 object.__getattribute__(self, name) 绕过，或用 self.__dict__[name]。
    """
    print("\n② __getattr__ vs __getattribute__")

    class Watcher:
        def __init__(self):
            self.x = 1
            self.y = 2

        def __getattr__(self, name):
            print(f"    [__getattr__] 找不到: {name!r}")
            raise AttributeError(name)

        def __getattribute__(self, name):
            print(f"    [__getattribute__] 访问: {name!r}")
            # 必须用 object.__getattribute__ 来实际读取，否则无限递归
            return object.__getattribute__(self, name)

    print("  访问 obj.x（存在的属性）:")
    w = Watcher()
    _ = w.x   # 只触发 __getattribute__，不触发 __getattr__

    print("  访问 obj.z（不存在的属性）:")
    try:
        _ = w.z   # 先触发 __getattribute__，找不到后触发 __getattr__
    except AttributeError:
        pass

    print("  结论：__getattr__ 只在找不到时触发，__getattribute__ 每次都触发")


def main():
    demo01_getattr_hook()
    demo02_getattr_vs_getattribute()


if __name__ == "__main__":
    main()
