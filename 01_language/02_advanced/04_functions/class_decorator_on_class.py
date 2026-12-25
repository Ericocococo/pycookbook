"""类装饰器阶段 2 —— 装饰类自身

Python 3.12。
运行: python class_decorator_on_class.py
（由 06_class_decorator.py 按顺序调用；也可单独运行）

演示：
  ④ 装饰类自身 A：自动添加 __repr__
  ⑤ 装饰类自身 B：单例模式
  ⑥ 装饰类自身 C：注册插件
"""

import functools


# ---------------------------------------------------------------------------
# ④ 装饰类自身：自动添加 __repr__
# ---------------------------------------------------------------------------

def auto_repr(cls):
    """给类自动添加 __repr__，展示所有 __init__ 参数"""
    def __repr__(self):
        attrs = vars(self)
        parts = ", ".join(f"{k}={v!r}" for k, v in attrs.items())
        return f"{type(self).__name__}({parts})"
    cls.__repr__ = __repr__
    return cls


@auto_repr
class Point:
    def __init__(self, x: float, y: float, label: str = ""):
        self.x = x
        self.y = y
        self.label = label


@auto_repr
class Color:
    def __init__(self, r: int, g: int, b: int):
        self.r = r
        self.g = g
        self.b = b


def demo04_auto_repr():
    """④ 装饰类：自动 __repr__"""
    print("\n④ 装饰类：auto_repr")
    p = Point(3.0, 4.0, label="A")
    c = Color(255, 128, 0)
    print(f"  {p}")
    print(f"  {c}")


# ---------------------------------------------------------------------------
# ⑤ 装饰类：单例模式
# ---------------------------------------------------------------------------

def singleton(cls):
    """单例装饰器：同一个类只能有一个实例"""
    instances: dict = {}

    @functools.wraps(cls)
    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]

    return get_instance


@singleton
class DatabaseConnection:
    def __init__(self, url: str):
        self.url = url
        print(f"  [DB] 建立连接: {url}")


def demo05_singleton():
    """⑤ 装饰类：单例"""
    print("\n⑤ 单例装饰器")
    db1 = DatabaseConnection("postgresql://localhost:5432/mydb")
    db2 = DatabaseConnection("sqlite:///other.db")   # 不会再建连接，返回已有实例
    print(f"  db1 is db2: {db1 is db2}")
    print(f"  url: {db1.url}")


# ---------------------------------------------------------------------------
# ⑥ 装饰类：插件注册
# ---------------------------------------------------------------------------

_HANDLERS: dict = {}


def register(event_name: str):
    """把类注册为某个事件的处理器"""
    def decorator(cls):
        _HANDLERS[event_name] = cls
        return cls
    return decorator


@register("order.created")
class OrderCreatedHandler:
    def handle(self, payload: dict):
        print(f"  [OrderCreated] 订单: {payload}")


@register("user.signup")
class UserSignupHandler:
    def handle(self, payload: dict):
        print(f"  [UserSignup] 用户: {payload}")


def dispatch(event_name: str, payload: dict):
    handler_cls = _HANDLERS.get(event_name)
    if handler_cls:
        handler_cls().handle(payload)
    else:
        print(f"  未知事件: {event_name!r}")


def demo06_plugin_registry():
    """⑥ 装饰类：插件注册表"""
    print("\n⑥ 插件注册")
    print(f"  已注册处理器: {list(_HANDLERS.keys())}")
    dispatch("order.created", {"id": 42, "amount": 99.9})
    dispatch("user.signup", {"username": "alice"})
    dispatch("payment.failed", {})


def main():
    demo04_auto_repr()
    demo05_singleton()
    demo06_plugin_registry()


if __name__ == "__main__":
    main()
