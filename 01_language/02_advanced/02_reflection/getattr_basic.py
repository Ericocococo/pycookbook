"""反射 —— getattr / setattr / delattr 基础读写

Python 3.12。运行: python getattr_basic.py
入口 01_getattr_family.py 按原顺序调用本模块 main()。

普通属性访问：obj.name（编译时确定）
反射属性访问：getattr(obj, "name")（运行时字符串决定）

两者在语义上完全等价，反射的价值在于属性名可以是变量、配置、用户输入。

演示：
  ① getattr：基础读取，以及 default 参数（最重要）
  ② setattr：动态写入属性
  ③ delattr：动态删除属性
"""


class Config:
    host = "localhost"
    port = 8080
    debug = False

    def __init__(self):
        self.name = "default"


# 类定义在阶段模块内，固定模块名使 getattr(cfg, "__class__") 仍显示入口脚本的 __main__ 前缀
Config.__module__ = "__main__"


# ---------------------------------------------------------------------------
# ① getattr
# ---------------------------------------------------------------------------

def demo01_getattr():
    """① getattr：动态读取属性

    getattr(obj, name)          等价于 obj.name，找不到抛 AttributeError
    getattr(obj, name, default) 找不到时返回 default，不抛异常

    第三个参数 default 非常重要——它让 getattr 变成"带兜底的安全读取"。
    """
    print("① getattr")

    cfg = Config()

    # 等价于 cfg.host
    print("  cfg.host:", getattr(cfg, "host"))

    # 属性名来自变量——这是反射的核心价值
    field = "port"
    print(f"  cfg.{field}:", getattr(cfg, field))

    # default 参数：找不到属性时返回默认值，而不是崩溃
    print("  不存在的字段（有 default）:", getattr(cfg, "timeout", 30))

    # 不带 default 且属性不存在：抛 AttributeError
    try:
        getattr(cfg, "nonexistent")
    except AttributeError as e:
        print("  不存在且无 default：", e)

    # 读取方法也可以——getattr 返回绑定方法对象
    method = getattr(cfg, "__class__")
    print("  getattr 读取类:", method)


# ---------------------------------------------------------------------------
# ② setattr
# ---------------------------------------------------------------------------

def demo02_setattr():
    """② setattr：动态写入属性

    setattr(obj, name, value) 等价于 obj.name = value
    能创建新属性，也能覆盖已有属性。
    """
    print("\n② setattr")

    cfg = Config()
    print("  修改前 host:", cfg.host)

    # 修改已有属性
    setattr(cfg, "host", "192.168.1.1")
    print("  修改后 host:", cfg.host)

    # 创建新属性（原来没有）
    setattr(cfg, "timeout", 30)
    print("  新增 timeout:", cfg.timeout)

    # 批量从字典设置属性（常见模式）
    updates = {"host": "10.0.0.1", "port": 9090, "debug": True}
    for key, value in updates.items():
        setattr(cfg, key, value)
    print("  批量更新后:", cfg.host, cfg.port, cfg.debug)


# ---------------------------------------------------------------------------
# ③ delattr
# ---------------------------------------------------------------------------

def demo03_delattr():
    """③ delattr：动态删除属性

    delattr(obj, name) 等价于 del obj.name
    只能删除实例属性，不能删除类属性（从实例上删）。
    """
    print("\n③ delattr")

    cfg = Config()
    cfg.extra = "临时字段"
    print("  删除前 extra:", cfg.extra)

    delattr(cfg, "extra")
    print("  删除后 hasattr extra:", hasattr(cfg, "extra"))

    # 删除不存在的属性：抛 AttributeError
    try:
        delattr(cfg, "nonexistent")
    except AttributeError as e:
        print("  删除不存在属性:", e)


def main():
    demo01_getattr()
    demo02_setattr()
    demo03_delattr()


if __name__ == "__main__":
    main()
