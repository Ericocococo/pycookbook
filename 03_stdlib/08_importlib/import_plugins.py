"""importlib 进阶 —— 与 __import__ 对比、插件加载器

标准库。Python 3.12。
运行: python import_plugins.py
（由 01_import_module.py 按顺序调用；也可单独运行）

演示：
  ④ 与 __import__ 对比：为什么推荐 import_module
  ⑤ 实际场景：插件加载器（根据名称列表批量导入）
"""
import importlib


def demo04_vs_builtin_import():
    """④ 与 __import__ 对比

    __import__ 是 Python import 语句的底层实现，接口反直觉：
      __import__("os.path") 返回的是顶层包 os，不是 os.path！
      要拿 os.path 还得再 getattr(os, "path")。

    import_module 行为符合直觉：
      import_module("os.path") 直接返回 os.path 模块。

    结论：除非写底层 import hook，永远用 import_module，不用 __import__。
    """
    print("\n④ 与 __import__ 对比")

    # __import__ 的反直觉行为
    result = __import__("os.path")
    print("  __import__('os.path') 返回:", result)            # <module 'os'>，不是 os.path！
    print("  类型:", type(result).__name__, "名称:", result.__name__)

    # import_module 符合直觉
    result2 = importlib.import_module("os.path")
    print("  import_module('os.path') 返回:", result2)        # <module 'posixpath'>
    print("  类型:", type(result2).__name__, "名称:", result2.__name__)


def demo05_plugin_loader():
    """⑤ 实际场景：插件加载器

    根据配置列表动态加载模块，是插件系统的最简实现。
    每个"插件"是一个标准 Python 模块，暴露统一的接口（如 run 函数）。
    """
    print("\n⑤ 插件加载器")

    # 模拟配置：要加载的标准库模块列表（当作"插件"演示）
    plugin_config = ["json", "base64", "hashlib"]

    plugins = {}
    errors = []

    for name in plugin_config:
        try:
            plugins[name] = importlib.import_module(name)
            print(f"  ✓ 加载插件: {name}")
        except ImportError as e:
            errors.append(name)
            print(f"  ✗ 加载失败: {name} — {e}")

    print(f"  成功 {len(plugins)} 个，失败 {len(errors)} 个")

    # 用加载到的模块做点事
    if "json" in plugins:
        result = plugins["json"].dumps({"plugin": "loaded"})
        print("  json 插件调用结果:", result)


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_vs_builtin_import()
    demo05_plugin_loader()


if __name__ == "__main__":
    main()
