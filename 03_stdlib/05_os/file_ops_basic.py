"""os 文件操作基础 —— remove / rename / replace / stat

标准库，无需安装。Python 3.12。
运行: python file_ops_basic.py
（由 03_file_ops.py 按顺序调用；也可单独运行）

演示：
  ① remove / unlink 删除文件
  ② rename / replace（原子替换）
  ③ stat：st_size / st_mtime / st_mode / st_ino 等字段含义

生成物放脚本旁 data/ 目录（已被 .gitignore 忽略），运行时清空重建。
"""
import os
import shutil
import time
from pathlib import Path


WORK = Path(__file__).parent / "data"


def setup():
    """准备干净的工作目录"""
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()


def demo01_remove():
    """① remove / unlink 删除文件"""
    f1 = WORK / "to_delete.txt"
    f2 = WORK / "also_delete.txt"
    f1.write_text("bye", encoding="utf-8")
    f2.write_text("bye", encoding="utf-8")

    print("① remove / unlink:")
    print("  删除前 f1 存在:", f1.exists())
    os.remove(str(f1))                       # 删除文件,不存在则 FileNotFoundError
    print("  os.remove 后 f1 存在:", f1.exists())

    os.unlink(str(f2))                       # unlink 是 remove 的别名(POSIX 命名习惯)
    print("  os.unlink 后 f2 存在:", f2.exists())

    # 安全删除:先检查存在性,避免异常
    missing = WORK / "ghost.txt"
    if os.path.exists(str(missing)):
        os.remove(str(missing))
    else:
        print("  ghost.txt 不存在,安全跳过")


def demo02_rename_replace():
    """② rename / replace（原子替换）"""
    print("② rename / replace:")

    src = WORK / "original.txt"
    src.write_text("原始内容", encoding="utf-8")

    dst = WORK / "renamed.txt"
    os.rename(str(src), str(dst))            # 同盘内接近原子;目标已存在的行为因 OS 而异
    print("  rename 后 original 存在:", src.exists(), "  renamed 存在:", dst.exists())

    # replace:Python 3.3+,原子性更好,目标已存在时直接覆盖(不报错)
    old_content = WORK / "old.txt"
    new_target = WORK / "final.txt"
    old_content.write_text("即将被覆盖", encoding="utf-8")
    new_target.write_text("旧内容", encoding="utf-8")

    os.replace(str(old_content), str(new_target))  # 原子覆盖 new_target
    print("  replace 覆盖后内容:", new_target.read_text(encoding="utf-8"))
    print("  replace 后 old.txt 存在:", old_content.exists())


def demo03_stat():
    """③ stat:st_size / st_mtime / st_mode / st_ino 等字段含义"""
    f = WORK / "stat_demo.txt"
    f.write_text("hello stat", encoding="utf-8")

    r = os.stat(str(f))
    print("③ os.stat() 字段含义:")
    print("  st_size  :", r.st_size, "字节(文件大小)")
    print("  st_mtime :", r.st_mtime, "->", time.ctime(r.st_mtime), "(最后修改时间)")
    print("  st_ctime :", r.st_ctime, "->", time.ctime(r.st_ctime),
          "(Win=创建时间 / Linux=inode变更时间)")
    print("  st_atime :", r.st_atime, "->", time.ctime(r.st_atime), "(最后访问时间)")
    print("  st_mode  :", oct(r.st_mode), "(权限位 + 文件类型掩码)")
    print("  st_ino   :", r.st_ino, "(inode 号,Windows NTFS 有值,FAT32 为 0)")
    print("  st_nlink :", r.st_nlink, "(硬链接数)")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_remove()
    print()
    demo02_rename_replace()
    print()
    demo03_stat()


if __name__ == "__main__":
    setup()
    main()
