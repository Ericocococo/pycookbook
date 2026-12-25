"""importlib.metadata 进阶 —— 模块映射、入口点、全量包列表

标准库。Python 3.12。
运行: python metadata_discovery.py
（由 03_metadata.py 按顺序调用；也可单独运行）

演示：
  ④ packages_distributions()：模块名 → 包名的反查
  ⑤ entry_points()：读取命令行入口点（CLI 注册信息）
  ⑥ packages()：列出所有已安装包
"""
import importlib.metadata as meta


def demo04_packages_distributions():
    """④ packages_distributions()：模块名 → 包名反查

    解决"我 import 的是 'PIL'，但 pip 里叫什么名字？"的问题。

    返回 dict，键是模块顶层名，值是包名列表（可能一对多）。
    """
    print("\n④ 模块名 → 包名反查")

    mapping = meta.packages_distributions()

    # 查几个常见的"模块名 ≠ 包名"例子
    interesting = ["PIL", "cv2", "sklearn", "bs4", "yaml", "dotenv"]
    for mod_name in interesting:
        pkg_names = mapping.get(mod_name, [])
        if pkg_names:
            print(f"  import {mod_name!r} → pip 包: {pkg_names}")
        else:
            print(f"  import {mod_name!r} → 未发现（可能未安装）")

    # 展示几个已安装的映射
    print("  已安装映射示例（前 8 条）:")
    shown = 0
    for mod, pkgs in sorted(mapping.items()):
        if mod != pkgs[0]:   # 只展示模块名 ≠ 包名的情况，更有意思
            print(f"    {mod!r:20s} → {pkgs}")
            shown += 1
            if shown >= 8:
                break


def demo05_entry_points():
    """⑤ entry_points()：CLI 入口点

    包安装时可以在 pyproject.toml / setup.cfg 里注册入口点：
      [project.scripts]
      my-tool = "mypackage.cli:main"

    安装后 pip 生成 my-tool 可执行文件，调用 mypackage.cli.main()。
    entry_points() 让你程序化地发现这些注册信息。

    术语：
      group       入口点分组，"console_scripts" 是 CLI 命令，
                  其他组用于插件系统（如 pytest 的 pytest11）
      value       "module:attr" 格式的引用字符串
    """
    print("\n⑤ entry_points 入口点")

    # 查看 console_scripts 分组（所有 CLI 命令）
    scripts = meta.entry_points(group="console_scripts")
    print(f"  已安装的 CLI 命令（共 {len(scripts)} 个，展示前 8 个）:")
    for ep in list(scripts)[:8]:
        print(f"    {ep.name:20s} → {ep.value}")

    # 加载入口点指向的函数（不用手动 import）
    # ep.load() 等价于 from module import attr
    if scripts:
        ep = list(scripts)[0]
        try:
            func = ep.load()
            print(f"  ep.load() 加载 '{ep.name}': {func}")
        except Exception as e:
            print(f"  ep.load() 示意（实际加载可能需要完整环境）: {e}")


def demo06_list_all_packages():
    """⑥ packages()：列出所有已安装包

    meta.packages_distributions() 包含了所有已安装包的模块映射。
    要获取所有包名+版本，用 meta.distributions()。
    """
    print("\n⑥ 所有已安装包")

    dists = list(meta.distributions())
    print(f"  已安装包总数: {len(dists)}")

    # 按名称排序，展示前 10 个
    sorted_dists = sorted(dists, key=lambda d: d.metadata["Name"].lower())
    print("  前 10 个包:")
    for d in sorted_dists[:10]:
        name = d.metadata["Name"]
        version = d.metadata["Version"]
        print(f"    {name:30s} {version}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_packages_distributions()
    demo05_entry_points()
    demo06_list_all_packages()


if __name__ == "__main__":
    main()
