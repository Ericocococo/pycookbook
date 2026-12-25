"""importlib.resources 进阶 —— 目录遍历、as_file、路径对比

标准库。Python 3.12。
运行: python resources_advanced.py
（由 04_resources.py 按顺序调用；也可单独运行）

演示：
  ④ 列出资源目录内容
  ⑤ as_file()：把资源导出为临时实体文件（兼容需要路径的第三方库）
  ⑥ 与 __file__ 拼路径的对比

说明：依赖 _demo_pkg/data/ 下的资源文件（config.json 等）。
"""
import importlib.resources as res
import json
import sys
from pathlib import Path


# 把当前目录加入 sys.path，让 _demo_pkg 可以被导入
sys.path.insert(0, str(Path(__file__).parent))


def demo04_iterdir():
    """④ 列出资源目录内容

    iterdir() 像 Path.iterdir()，返回目录下所有条目的 Traversable。
    """
    print("\n④ 列出资源目录")

    data_dir = res.files("_demo_pkg") / "data"
    print("  data/ 目录下的文件:")
    for item in data_dir.iterdir():
        print(f"    {item.name}")


def demo05_as_file():
    """⑤ as_file()：导出为临时实体路径

    某些第三方库（如 sqlite3.connect、PIL.Image.open）只接受真实文件路径，
    不接受 Traversable 对象。as_file() 把资源导出为临时文件，用完自动删除。

    用法：with res.as_file(traversable) as path:
    """
    print("\n⑤ as_file() 导出临时路径")

    config_ref = res.files("_demo_pkg") / "data" / "config.json"

    with res.as_file(config_ref) as path:
        print("  临时路径类型:", type(path).__name__)
        print("  路径:", path)
        print("  文件存在:", path.exists())
        # 这里可以把 path 传给任何只接受路径的库
        content = json.loads(path.read_text(encoding="utf-8"))
        print("  读取结果:", content)


def demo06_vs_file_path():
    """⑥ 与 __file__ 拼路径对比

    __file__ 方式的问题：
      - 打包成 zip 时 __file__ 不存在
      - 打包成冻结可执行（PyInstaller）时路径错误
      - 直接依赖文件系统，在某些只读环境里不可用

    importlib.resources 方式：
      - 在所有场景下都能找到资源
      - 明确声明"这是包的资源"，不依赖运行时目录

    在本地开发阶段两种方式效果一样；
    只要代码可能被打包发布，就应该用 importlib.resources。
    """
    print("\n⑥ __file__ 拼路径 vs importlib.resources")

    # __file__ 方式（脆弱）
    old_way = Path(__file__).parent / "_demo_pkg" / "data" / "config.json"
    print("  __file__ 方式路径:", old_way)
    print("  当前存在:", old_way.exists())

    # importlib.resources 方式（健壮）
    new_way = res.files("_demo_pkg") / "data" / "config.json"
    content = new_way.read_text(encoding="utf-8")
    print("  importlib.resources 读取成功，长度:", len(content), "字节")
    print("  在打包环境下 importlib.resources 仍能工作，__file__ 方式可能失败")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_iterdir()
    demo05_as_file()
    demo06_vs_file_path()


if __name__ == "__main__":
    main()
