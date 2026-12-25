"""importlib.resources 基础 —— files() 与文本/二进制读取

标准库。Python 3.12。
运行: python resources_files.py
（由 04_resources.py 按顺序调用；也可单独运行）

演示：
  ① files()：获取资源路径对象（推荐，Python 3.9+）
  ② 读取文本文件
  ③ 读取二进制文件

说明：依赖 _demo_pkg/data/config.json 与 words.txt。
"""
import importlib.resources as res
import json
import sys
from pathlib import Path


# 把当前目录加入 sys.path，让 _demo_pkg 可以被导入
sys.path.insert(0, str(Path(__file__).parent))


def demo01_files():
    """① files()：获取资源路径对象（Traversable）

    术语：
      Traversable  类路径对象，支持 / 操作符拼接子路径、read_text()、read_bytes()、
                   iterdir() 等，但不一定是真实磁盘路径（zip 内部也可以）

    res.files(package) 返回包目录对应的 Traversable，
    然后用 / 拼子路径，和 pathlib.Path 一样直觉。
    """
    print("① files() 获取资源路径")

    # 获取 _demo_pkg 的根目录
    pkg_root = res.files("_demo_pkg")
    print("  包根目录:", pkg_root)
    print("  类型:", type(pkg_root).__name__)

    # 拼子路径访问文件
    config_ref = pkg_root / "data" / "config.json"
    print("  config.json 路径对象:", config_ref)


def demo02_read_text():
    """② 读取文本文件

    read_text(encoding=...) 直接返回字符串，最常用。
    """
    print("\n② 读取文本文件")

    # 方式一：files() + / + read_text（推荐）
    text = (res.files("_demo_pkg") / "data" / "words.txt").read_text(encoding="utf-8")
    print("  words.txt 内容:")
    for line in text.splitlines():
        print("   ", line)

    # 方式二：直接访问 JSON
    json_text = (res.files("_demo_pkg") / "data" / "config.json").read_text(encoding="utf-8")
    config = json.loads(json_text)
    print("  config.json 解析结果:", config)


def demo03_read_bytes():
    """③ 读取二进制文件

    图片、模型权重、SQLite 数据库等二进制资源用 read_bytes()。
    """
    print("\n③ 读取二进制")

    raw = (res.files("_demo_pkg") / "data" / "config.json").read_bytes()
    print("  读取到字节数:", len(raw))
    print("  前 20 字节:", raw[:20])


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_files()
    demo02_read_text()
    demo03_read_bytes()


if __name__ == "__main__":
    main()
