"""dunder 属性 —— 模块级（身份类）：__file__ / __name__ / __doc__ / __package__ / __spec__

dunder = double underscore，Python 约定的特殊名称前后各两个下划线。
Python 3.12。运行: python module_identity.py
入口 01_module.py 按原顺序调用本模块 main()；sys.modules["__main__"] 即入口脚本。

演示：
  ① __file__：当前文件路径，常配合 pathlib 定位资源
  ② __name__：直接运行时为 '__main__'，被 import 时为模块名
  ③ __doc__：模块/函数/类的 docstring
  ④ __package__ / __spec__：包信息（顶层脚本两者均为 None）
"""

import os
import sys
from pathlib import Path


# 阶段模块被入口导入时 sys.modules["__main__"] 是入口脚本 01_module.py；
# 单独运行本模块时则是本阶段脚本，两种方式都能演示模块级 dunder 属性
_main_module = sys.modules["__main__"]


# ---------------------------------------------------------------------------
# ① __file__
# ---------------------------------------------------------------------------

def demo01_file():
    """① __file__ —— 当前 .py 文件路径，配合 pathlib 定位同级资源"""
    print("① __file__")

    print(f"  __file__ = {_main_module.__file__}")
    p = Path(_main_module.__file__)
    print(f"  Path(__file__).parent      = {p.parent}")
    print(f"  Path(__file__).resolve()   = {p.resolve()}")
    # 最常见的用法：定位项目根或同级 data/ 目录
    print(f"  Path(__file__).parent / 'data' = {p.parent / 'data'}")


# ---------------------------------------------------------------------------
# ② __name__
# ---------------------------------------------------------------------------

def demo02_name():
    """② __name__ —— 直接运行时为 '__main__'，import 时为包路径"""
    print("\n② __name__")

    print(f"  __name__ = {_main_module.__name__!r}")
    print(f"  是否直接运行: {_main_module.__name__ == '__main__'}")

    # os 模块被 import，它的 __name__ 就是 'os'
    print(f"  os.__name__ = {os.__name__!r}")


# ---------------------------------------------------------------------------
# ③ __doc__
# ---------------------------------------------------------------------------

def demo03_doc():
    """③ __doc__ —— 对象开头的 docstring，没写则为 None"""
    print("\n③ __doc__")

    print(f"  本模块: {_main_module.__doc__[:40]!r}...")
    print(f"  os.__doc__[:40]:  {os.__doc__[:40]!r}...")
    print(f"  demo03_doc.__doc__[:30]: {demo03_doc.__doc__[:30]!r}...")


# ---------------------------------------------------------------------------
# ④ __package__ / __spec__
# ---------------------------------------------------------------------------

def demo04_package_spec():
    """④ __package__ / __spec__ —— 包名和模块规格；顶层脚本两者均为 None"""
    print("\n④ __package__ / __spec__")

    print(f"  __package__ = {_main_module.__package__!r}")
    print(f"  __spec__    = {_main_module.__spec__!r}            # 顶层脚本为 None")

    print(f"  os.__package__ = {os.__package__!r}")
    print(f"  os.__spec__    = {os.__spec__}")          # ModuleSpec 对象


def main():
    demo01_file()
    demo02_name()
    demo03_doc()
    demo04_package_spec()


if __name__ == "__main__":
    main()
