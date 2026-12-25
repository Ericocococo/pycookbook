"""os.path 基础 —— join / split / dirname / basename / splitext / splitdrive

标准库，无需安装。Python 3.12。
运行: python path_basics.py
（由 01_path.py 按顺序调用；也可单独运行）

本阶段演示：
  ① join / split / dirname / basename / splitext / splitdrive

生成物放脚本旁 data/ 目录（已被 .gitignore 忽略），运行时清空重建。
"""
import os
import os.path
import shutil
from pathlib import Path


WORK = Path(__file__).parent / "data"


def setup():
    """准备干净的工作目录"""
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()


def demo01_join_split():
    """① join / split / dirname / basename / splitext / splitdrive"""
    print("① join / split / dirname / basename / splitext / splitdrive:")

    # join:跨平台路径拼接(自动使用当前系统分隔符)
    joined = os.path.join("home", "user", "projects", "main.py")
    print("  join('home','user','projects','main.py'):", joined)

    # split:分成 (头部目录, 尾部文件名) 两部分
    p = os.path.join("home", "user", "projects", "main.py")
    head, tail = os.path.split(p)
    print("  split ->  head:", head, " tail:", tail)

    # dirname / basename:分别取目录部分和文件名部分
    print("  dirname :", os.path.dirname(p))
    print("  basename:", os.path.basename(p))

    # splitext:分离主文件名与扩展名(只取最后一个点)
    print("  splitext('main.py')      :", os.path.splitext("main.py"))
    print("  splitext('archive.tar.gz'):", os.path.splitext("archive.tar.gz"))

    # splitdrive:分离盘符与路径(Windows 有盘符,其他系统盘符为空字符串)
    if os.name == "nt":
        demo_path = r"C:\Users\user\Desktop\file.txt"
    else:
        demo_path = "/home/user/file.txt"
    drive, rest = os.path.splitdrive(demo_path)
    print(f"  splitdrive({demo_path!r})")
    print(f"    drive={drive!r}, rest={rest!r}")


def main():
    """按顺序运行本阶段全部 demo。"""
    setup()
    demo01_join_split()


if __name__ == "__main__":
    main()
