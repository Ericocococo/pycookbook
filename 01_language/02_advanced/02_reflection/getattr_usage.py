"""反射 —— hasattr 与 getattr 实际场景：命令分发、字典转属性

Python 3.12。运行: python getattr_usage.py
入口 01_getattr_family.py 按原顺序调用本模块 main()。

演示：
  ④ hasattr：检查属性是否存在（以及为什么它不可靠）
  ⑤ 实际场景 A：命令分发器（根据字符串名称调用方法）
  ⑥ 实际场景 B：字典 → 对象属性映射
"""

from getattr_basic import Config


class Robot:
    def go(self):    return "前进"
    def stop(self):  return "停止"
    def turn(self):  return "转弯"
    def status(self): return "状态正常"


# ---------------------------------------------------------------------------
# ④ hasattr
# ---------------------------------------------------------------------------

def demo04_hasattr():
    """④ hasattr：检查属性是否存在

    hasattr(obj, name) 内部实现是：
      try: getattr(obj, name); return True
      except AttributeError: return False

    这意味着：
      - 如果 __getattr__ 里抛了其他异常，hasattr 会把它当作"不存在"（Python 3.2 前的行为）
      - Python 3.2+ 只捕获 AttributeError，其他异常会向上传播
      - 更精确的写法是直接 try/getattr/except AttributeError
    """
    print("\n④ hasattr")

    cfg = Config()

    print("  hasattr host:", hasattr(cfg, "host"))        # True（类属性）
    print("  hasattr name:", hasattr(cfg, "name"))        # True（实例属性）
    print("  hasattr 不存在:", hasattr(cfg, "xyz"))       # False

    # hasattr 的常见用途：特性检测（duck typing）
    for obj in [cfg, "hello", 42, [1, 2, 3]]:
        has_len = hasattr(obj, "__len__")
        print(f"  {type(obj).__name__:8s} 有 __len__: {has_len}")


# ---------------------------------------------------------------------------
# ⑤ 实际场景 A：命令分发器
# ---------------------------------------------------------------------------

def demo05_command_dispatch():
    """⑤ 实际场景：命令分发器

    根据字符串命令名，动态调用对象上的方法。
    这是 getattr 最经典的用途，避免了大段 if/elif 链。
    """
    print("\n⑤ 命令分发器")

    robot = Robot()

    # 不用 getattr 的写法（冗长）：
    # if cmd == "go": robot.go()
    # elif cmd == "stop": robot.stop()
    # ...

    # 用 getattr 的写法（简洁，可扩展）：
    commands = ["go", "turn", "stop", "fly"]   # "fly" 不存在，测试兜底

    for cmd in commands:
        handler = getattr(robot, cmd, None)     # 找不到返回 None
        if handler is not None and callable(handler):
            result = handler()
            print(f"  {cmd}: {result}")
        else:
            print(f"  {cmd}: 未知命令，忽略")


# ---------------------------------------------------------------------------
# ⑥ 实际场景 B：字典 → 属性访问
# ---------------------------------------------------------------------------

def demo06_dict_to_attrs():
    """⑥ 实际场景：字典映射为属性访问风格

    配置通常以 dict 形式从 JSON/YAML 读入，但 cfg["host"] 不如 cfg.host 易读。
    用 setattr 把 dict 的键值对映射为对象属性，即可用点号访问。
    """
    print("\n⑥ 字典 → 属性映射")

    # 简单实现
    class Namespace:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

        def __repr__(self):
            return f"Namespace({vars(self)})"

    raw_config = {"host": "localhost", "port": 5432, "db": "mydb", "timeout": 10}
    cfg = Namespace(**raw_config)

    print("  cfg.host:", cfg.host)
    print("  cfg.port:", cfg.port)
    print("  repr:", cfg)

    # Python 标准库里的等价物：argparse.Namespace 就是这么实现的
    import argparse
    ns = argparse.Namespace(host="localhost", port=5432)
    print("  argparse.Namespace:", ns)
    print("  ns.host:", ns.host)


def main():
    demo04_hasattr()
    demo05_command_dispatch()
    demo06_dict_to_attrs()


if __name__ == "__main__":
    main()
