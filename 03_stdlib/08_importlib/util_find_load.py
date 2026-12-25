"""importlib.util 基础 —— find_spec 与从路径加载模块

标准库。Python 3.12。
运行: python util_find_load.py
（由 02_util.py 按顺序调用；也可单独运行）

演示：
  ① find_spec：检查模块/包是否存在
  ② spec_from_file_location + module_from_spec + exec_module：从路径加载模块
"""
import importlib.util
from pathlib import Path


def demo01_find_spec():
    """① find_spec：检查模块是否存在（不导入）

    术语：
      ModuleSpec  描述一个模块的元数据：名称、来源路径、loader、submodule_search_locations 等
      find_spec   在 sys.path 和 sys.meta_path 里搜索模块规格，找不到返回 None

    用途：
      - 判断第三方包是否已安装（比 try/import/except 更快，不执行模块代码）
      - 获取模块文件路径（不导入）
    """
    print("① find_spec 检查模块")

    # 检查标准库模块
    spec = importlib.util.find_spec("json")
    print("  json 的 spec:", spec)
    print("  json 文件位置:", spec.origin)

    # 检查不存在的模块
    spec_missing = importlib.util.find_spec("this_does_not_exist")
    print("  不存在的模块 spec:", spec_missing)   # None

    # 判断第三方包是否已安装（推荐方式）
    packages_to_check = ["numpy", "requests", "pip", "setuptools"]
    for pkg in packages_to_check:
        installed = importlib.util.find_spec(pkg) is not None
        print(f"  {pkg:12s} 已安装: {installed}")


def demo02_load_from_path():
    """② 从任意路径加载 .py 文件

    三步固定模式（Python 3.5+）：
      1. spec_from_file_location(name, path)  创建规格
      2. module_from_spec(spec)               创建空模块对象
      3. spec.loader.exec_module(mod)         执行模块代码，填充模块对象

    name 是你给它起的名字（随意，不需要和文件名一致）。
    不会修改 sys.path，不影响其他 import。
    """
    print("\n② 从路径加载模块")

    # 先创建一个临时 .py 文件作为演示
    tmp_path = Path(__file__).parent / "_tmp_plugin.py"
    tmp_path.write_text(
        "# 这是一个临时插件文件\n"
        "PLUGIN_NAME = 'demo_plugin'\n"
        "VERSION = (1, 0, 0)\n"
        "\n"
        "def greet(name):\n"
        "    return f'Hello from {PLUGIN_NAME}, {name}!'\n",
        encoding="utf-8",
    )

    try:
        # 三步加载
        spec = importlib.util.spec_from_file_location("my_plugin", tmp_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)          # 执行模块代码

        # 现在 mod 就是加载好的模块
        print("  模块名:", mod.__name__)
        print("  PLUGIN_NAME:", mod.PLUGIN_NAME)
        print("  VERSION:", mod.VERSION)
        print("  greet('world'):", mod.greet("world"))
    finally:
        tmp_path.unlink(missing_ok=True)      # 清理临时文件


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_find_spec()
    demo02_load_from_path()


if __name__ == "__main__":
    main()
