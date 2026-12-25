"""反射 —— 综合场景：属性代理与点号访问的 dict

Python 3.12。运行: python magic_proxy.py
入口 03_magic_attrs.py 按原顺序调用本模块 main()。

演示：
  ⑤ 综合场景 A：属性代理（把访问转发给内部对象）
  ⑥ 综合场景 B：点号访问的 dict（类 JavaScript 风格）
"""


# ---------------------------------------------------------------------------
# ⑤ 综合场景 A：属性代理
# ---------------------------------------------------------------------------

def demo05_proxy():
    """⑤ 属性代理：把点号访问转发给内部对象

    代理模式：外层对象暴露与内层相同的接口，
    但可以在转发前后加日志、权限检查、缓存等。
    """
    print("\n⑤ 属性代理")

    class LoggingProxy:
        """给任意对象套一层日志，记录每次属性访问"""
        def __init__(self, target):
            # 直接写 self._target = target 会触发自定义 __setattr__，
            # 所以用 object.__setattr__ 绕过
            object.__setattr__(self, "_target", target)

        def __getattr__(self, name):
            target = object.__getattribute__(self, "_target")
            value = getattr(target, name)
            print(f"    [proxy] 访问 .{name} → {value!r}")
            return value

        def __setattr__(self, name, value):
            target = object.__getattribute__(self, "_target")
            print(f"    [proxy] 设置 .{name} = {value!r}")
            setattr(target, name, value)

    class Model:
        def __init__(self):
            self.name = "Alice"
            self.age = 30

    m = Model()
    proxy = LoggingProxy(m)
    print("  读取 name:", proxy.name)
    proxy.age = 31
    print("  m.age 实际值:", m.age)


# ---------------------------------------------------------------------------
# ⑥ 综合场景 B：点号访问的 dict
# ---------------------------------------------------------------------------

def demo06_dot_dict():
    """⑥ 点号访问的 dict（AttrDict）

    让 d["key"] 和 d.key 等价。
    常见于配置对象、API 响应解析。

    实现要点：
      - 继承 dict，存储仍在 dict 里
      - __getattr__ 把属性访问转给 dict 的键
      - __setattr__ 把属性赋值转给 dict 的键
    """
    print("\n⑥ AttrDict：点号访问的字典")

    class AttrDict(dict):
        def __getattr__(self, name):
            try:
                return self[name]
            except KeyError:
                raise AttributeError(name)

        def __setattr__(self, name, value):
            self[name] = value

        def __delattr__(self, name):
            try:
                del self[name]
            except KeyError:
                raise AttributeError(name)

    config = AttrDict(host="localhost", port=5432)
    print("  config['host']:", config["host"])
    print("  config.host:", config.host)      # 等价

    config.debug = True                        # 等价于 config["debug"] = True
    print("  config:", dict(config))

    del config.port
    print("  删除 port 后:", dict(config))


def main():
    demo05_proxy()
    demo06_dot_dict()


if __name__ == "__main__":
    main()
