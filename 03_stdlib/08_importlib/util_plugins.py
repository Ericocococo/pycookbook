"""importlib.util 进阶 —— 注册 sys.modules 与插件目录扫描

标准库。Python 3.12。
运行: python util_plugins.py
（由 02_util.py 按顺序调用；也可单独运行）

演示：
  ③ 加载后注册到 sys.modules：让其他代码也能用
  ④ 实际场景：插件发现——扫描目录，加载所有 .py 文件
"""
import importlib.util
import sys
from pathlib import Path


def demo03_register_in_sys_modules():
    """③ 加载后注册到 sys.modules

    默认情况下，从路径加载的模块不在 sys.modules 里，
    其他代码无法通过 import 名称 找到它。

    如果你想让它可以被 import，需要手动注册：
      sys.modules[name] = mod

    注册后就像正常安装的包一样，import name 直接可用。
    """
    print("\n③ 注册到 sys.modules")

    tmp_path = Path(__file__).parent / "_tmp_registered.py"
    tmp_path.write_text(
        "VALUE = 42\n"
        "def hello(): return 'registered module'\n",
        encoding="utf-8",
    )

    try:
        spec = importlib.util.spec_from_file_location("my_registered_mod", tmp_path)
        mod = importlib.util.module_from_spec(spec)

        # 注册到 sys.modules（注册后才能被 import 发现）
        sys.modules["my_registered_mod"] = mod
        spec.loader.exec_module(mod)

        # 现在可以用普通 import（或 import_module）
        import importlib as _il
        retrieved = _il.import_module("my_registered_mod")
        print("  通过 import_module 获取注册的模块:", retrieved.hello())
        print("  VALUE:", retrieved.VALUE)
        print("  是同一个对象:", retrieved is mod)
    finally:
        # 清理
        sys.modules.pop("my_registered_mod", None)
        tmp_path.unlink(missing_ok=True)


def demo04_plugin_discovery():
    """④ 实际场景：扫描目录，动态加载所有插件

    插件系统的常见实现：
      1. 约定插件目录和接口（如每个 .py 文件暴露 run() 函数）
      2. 启动时扫描目录，加载所有 .py 文件
      3. 调用统一接口

    这种方式不需要修改主程序，添加插件只需放入目录即可。
    """
    print("\n④ 插件目录扫描")

    # 创建一个临时插件目录
    plugin_dir = Path(__file__).parent / "_tmp_plugins"
    plugin_dir.mkdir(exist_ok=True)

    # 写几个假插件
    plugins_source = {
        "plugin_a.py": "NAME='插件A'\ndef run(): return 'A 执行了'\n",
        "plugin_b.py": "NAME='插件B'\ndef run(): return 'B 执行了'\n",
        "plugin_c.py": "NAME='插件C'\ndef run(): return 'C 执行了'\n",
    }
    for fname, src in plugins_source.items():
        (plugin_dir / fname).write_text(src, encoding="utf-8")

    try:
        loaded = []
        for py_file in sorted(plugin_dir.glob("*.py")):
            name = py_file.stem   # 文件名去掉 .py 作为模块名
            spec = importlib.util.spec_from_file_location(name, py_file)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            loaded.append(mod)
            print(f"  加载: {mod.NAME}")

        # 统一调用 run() 接口
        print("  --- 执行所有插件 ---")
        for mod in loaded:
            print(" ", mod.run())
    finally:
        # 清理
        import shutil
        shutil.rmtree(plugin_dir, ignore_errors=True)


def main():
    """按顺序运行本阶段全部 demo。"""
    demo03_register_in_sys_modules()
    demo04_plugin_discovery()


if __name__ == "__main__":
    main()
