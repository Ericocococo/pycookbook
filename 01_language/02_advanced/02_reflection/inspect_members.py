"""反射 —— inspect 模块（成员与签名）：getmembers / signature

标准库。Python 3.12。运行: python inspect_members.py
入口 04_inspect.py 按原顺序调用本模块 main()。

本阶段还定义示例类/函数 Shape / Circle / greet，供 inspect_source.py 与
inspect_stack_docs.py 通过 import 共用。

演示：
  ① getmembers()：列举对象所有成员（可过滤）
  ② signature()：函数/方法的参数签名
"""
import inspect


# 用于演示的示例类和函数
class Shape:
    """几何形状基类"""
    color: str = "black"

    def __init__(self, color: str = "black"):
        self.color = color

    def area(self) -> float:
        """返回面积，子类实现"""
        raise NotImplementedError

    @classmethod
    def from_string(cls, s: str) -> "Shape":
        """从字符串解析"""
        return cls()

    @staticmethod
    def validate_color(color: str) -> bool:
        """校验颜色名"""
        return isinstance(color, str) and len(color) > 0


class Circle(Shape):
    """圆形"""
    def __init__(self, radius: float, color: str = "black"):
        super().__init__(color)
        self.radius = radius

    def area(self) -> float:
        import math
        return math.pi * self.radius ** 2


def greet(name: str, greeting: str = "你好", *, loud: bool = False) -> str:
    """打招呼函数

    Args:
        name: 对象名称
        greeting: 招呼语
        loud: 是否大写输出
    """
    msg = f"{greeting}, {name}!"
    return msg.upper() if loud else msg


# ---------------------------------------------------------------------------
# ① getmembers()
# ---------------------------------------------------------------------------

def demo01_getmembers():
    """① getmembers()：列举所有成员

    inspect.getmembers(obj) 返回 (name, value) 元组列表，
    等价于 [(n, getattr(obj, n)) for n in dir(obj)]，但更健壮（处理 descriptor 边界情况）。

    第二参数是过滤谓词（predicate），常用：
      inspect.isfunction / ismethod / isclass / isbuiltin / isdatadescriptor
    """
    print("① getmembers()")

    c = Circle(5)

    # 只看方法
    methods = inspect.getmembers(c, predicate=inspect.ismethod)
    print("  Circle 实例方法:")
    for name, method in methods:
        if not name.startswith("_"):
            print(f"    {name}: {method}")

    # 类上的函数（未绑定）
    functions = inspect.getmembers(Circle, predicate=inspect.isfunction)
    print("  Circle 类函数（不含双下划线）:")
    for name, fn in functions:
        if not name.startswith("_"):
            print(f"    {name}")

    # 只看属性（非方法）
    attrs = [(n, v) for n, v in inspect.getmembers(c)
             if not callable(v) and not n.startswith("_")]
    print("  非方法属性:", attrs)


# ---------------------------------------------------------------------------
# ② signature()
# ---------------------------------------------------------------------------

def demo02_signature():
    """② signature()：函数参数签名

    inspect.signature(func) 返回 Signature 对象，包含：
      - parameters：OrderedDict，键是参数名，值是 Parameter 对象
      - return_annotation：返回值类型注解

    Parameter 对象包含：
      - name           参数名
      - kind           参数类型（POSITIONAL_ONLY / POSITIONAL_OR_KEYWORD / VAR_POSITIONAL / KEYWORD_ONLY / VAR_KEYWORD）
      - default        默认值（Parameter.empty 表示无默认值）
      - annotation     类型注解

    用途：框架在运行时检查函数接口（FastAPI 就大量用这个实现参数注入）。
    """
    print("\n② signature()")

    sig = inspect.signature(greet)
    print("  函数签名:", sig)

    for name, param in sig.parameters.items():
        kind_name = param.kind.name   # 参数类别字符串
        default = "(无默认值)" if param.default is inspect.Parameter.empty else repr(param.default)
        annotation = param.annotation if param.annotation is not inspect.Parameter.empty else "未注解"
        print(f"    {name}: kind={kind_name}, default={default}, annotation={annotation}")

    print("  返回值注解:", sig.return_annotation)

    # 用 bind() 模拟调用，验证参数合法性
    try:
        bound = sig.bind("Alice", loud=True)
        bound.apply_defaults()     # 填充有默认值的参数
        print("  bind 结果:", dict(bound.arguments))
    except TypeError as e:
        print("  参数错误:", e)


def main():
    # 入口调用时类仍按入口脚本的 __main__ 呈现，保持绑定方法/类 repr 的演示输出
    Shape.__module__ = "__main__"
    Circle.__module__ = "__main__"
    demo01_getmembers()
    demo02_signature()


if __name__ == "__main__":
    main()
