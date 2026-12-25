"""dunder 属性 —— 模块级（元数据类）：__dict__ / __cached__ / __all__ / __version__ / 其他属性

dunder = double underscore，Python 约定的特殊名称前后各两个下划线。
Python 3.12。运行: python module_metadata.py
入口 01_module.py 按原顺序调用本模块 main()；sys.modules["__main__"] 即入口脚本。

演示：
  ⑤ __dict__：模块的全局命名空间字典
  ⑥ __cached__：.pyc 字节码缓存路径
  ⑦ __all__ / __version__ / __author__：约定俗成的元数据
  ⑧ __builtins__ / __loader__ / __annotations__：其他模块级属性
"""

import os
import sys
from typing import Any


# 阶段模块被入口导入时 sys.modules["__main__"] 是入口脚本 01_module.py；
# 单独运行本模块时则是本阶段脚本
_main_module = sys.modules["__main__"]


# ---------------------------------------------------------------------------
# ⑤ __dict__
# ---------------------------------------------------------------------------

def demo05_dict():
    """⑤ __dict__ —— 模块的全局命名空间字典，包含所有定义的变量和函数"""
    print("\n⑤ __dict__")

    # 看 os 模块里有哪些名字
    keys = sorted(os.__dict__.keys())[:8]
    print(f"  os.__dict__ 前 8 个 key: {keys}")
    print(f"  'path' in os.__dict__: {'path' in os.__dict__}")


# ---------------------------------------------------------------------------
# ⑥ __cached__
# ---------------------------------------------------------------------------

def demo06_cached():
    """⑥ __cached__ —— 对应的 .pyc 字节码缓存路径；顶层脚本为 None"""
    print("\n⑥ __cached__")

    cached = _main_module.__dict__.get("__cached__")          # 顶层脚本可能没有这个属性
    print(f"  本脚本: {cached!r}")
    os_cached = getattr(os, "__cached__", None)
    print(f"  os:      {os_cached!r}")


# ---------------------------------------------------------------------------
# ⑦ __all__ / __version__ / __author__
# ---------------------------------------------------------------------------

__version__ = "1.0.0"
__author__ = "pycookbook"

def demo07_metadata():
    """⑦ __all__ / __version__ / __author__ —— 约定俗成，非内置，可被工具读取"""
    print("\n⑦ 约定俗成的元数据")

    print(f"  __version__ = {__version__!r}        # setuptools 读取包版本")
    print(f"  __author__  = {__author__!r}")

    # __all__ 控制 from module import * 导出哪些名字
    # 通常定义在模块顶部，这里演示它的值
    all_example: list[str] = ["demo01", "demo02"]  # 示意，不实际定义 __all__
    print(f"  __all__ = {all_example}  # 控制 from xx import *")


# ---------------------------------------------------------------------------
# ⑧ __builtins__ / __loader__ / __annotations__
# ---------------------------------------------------------------------------

def demo08_others():
    """⑧ 其他模块属性：内置命名空间、加载器、模块级注解"""
    print("\n⑧ 其他模块级属性")

    # __builtins__ 包含所有内置函数/异常
    builtins_mod = _main_module.__dict__.get("__builtins__")
    if isinstance(builtins_mod, dict):
        print(f"  __builtins__[:5]: {list(builtins_mod.keys())[:5]} (REPL 模式)")
    else:
        print(f"  __builtins__ = {builtins_mod}")

    # __loader__ 记录加载此模块的加载器
    loader = _main_module.__dict__.get("__loader__")
    print(f"  __loader__ = {loader!r}")

    # __annotations__ 模块级别的类型注解字典
    anns: dict[str, Any] = {}   # ← 这里 __annotations__ 为空，实际是 from __future__ import annotations 的效果
    print(f"  __annotations__ = {anns}  # 模块级类型注解（PEP 563 下为字符串）")


def main():
    demo05_dict()
    demo06_cached()
    demo07_metadata()
    demo08_others()


if __name__ == "__main__":
    main()
