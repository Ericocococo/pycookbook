"""os 文件权限与链接 —— access / chmod / link / symlink

标准库，无需安装。Python 3.12。
运行: python file_ops_permissions.py
（由 03_file_ops.py 按顺序调用；也可单独运行）

演示：
  ④ access：F_OK / R_OK / W_OK / X_OK
  ⑤ chmod：修改权限位（Windows 只支持只读/可写两档）
  ⑥ link / symlink / readlink（Windows 需管理员或开发者模式，否则优雅跳过）

生成物放脚本旁 data/ 目录（已被 .gitignore 忽略），运行时清空重建。
"""
import os
import stat

from file_ops_basic import WORK, setup


def demo04_access():
    """④ access：F_OK / R_OK / W_OK / X_OK"""
    f = WORK / "access_test.txt"
    f.write_text("test", encoding="utf-8")
    f_str = str(f)

    print("④ os.access(路径, 模式):检查真实权限(不同于 stat 的所有者权限)")
    print("  F_OK(存在)   :", os.access(f_str, os.F_OK), type(os.access(f_str, os.F_OK)))
    print("  R_OK(可读)   :", os.access(f_str, os.R_OK))
    print("  W_OK(可写)   :", os.access(f_str, os.W_OK))
    print("  X_OK(可执行) :", os.access(f_str, os.X_OK))
    print("  F_OK(不存在) :", os.access(str(WORK / "ghost.txt"), os.F_OK))


def demo05_chmod():
    """⑤ chmod：修改权限位（Windows 只支持只读/可写两档）"""
    f = WORK / "chmod_test.txt"
    f.write_text("test data", encoding="utf-8")
    f_str = str(f)

    print("⑤ os.chmod(修改权限位):")
    print("  修改前 W_OK:", os.access(f_str, os.W_OK))

    # stat.S_IREAD = 0o444(只读);stat.S_IWRITE = 0o200(可写)
    os.chmod(f_str, stat.S_IREAD)            # 设为只读
    print("  chmod(S_IREAD=只读) 后 W_OK:", os.access(f_str, os.W_OK))

    os.chmod(f_str, stat.S_IREAD | stat.S_IWRITE)  # 恢复可写
    print("  chmod(S_IREAD|S_IWRITE) 恢复后 W_OK:", os.access(f_str, os.W_OK))

    if os.name != "nt":
        # Unix 完整权限位示例(Windows 会忽略执行位等)
        os.chmod(f_str, 0o644)               # rw-r--r--
        print("  chmod(0o644) mode:", oct(os.stat(f_str).st_mode))


def demo06_link_symlink():
    """⑥ link / symlink / readlink（Windows 需管理员或开发者模式,否则优雅跳过）"""
    src = WORK / "linkable.txt"
    src.write_text("被链接的文件内容", encoding="utf-8")
    src_str = str(src)

    print("⑥ link / symlink / readlink:")

    # 硬链接:两个目录项指向同一 inode(修改任一文件另一个也变)
    hard = WORK / "hardlink.txt"
    try:
        os.link(src_str, str(hard))
        same_inode = os.stat(src_str).st_ino == os.stat(str(hard)).st_ino
        print("  硬链接创建成功  inode 相同:", same_inode)
        print("  硬链接 nlink:", os.stat(src_str).st_nlink, "(应为 2)")
    except OSError as e:
        print("  硬链接跳过:", e)

    # 符号链接:快捷方式,指向目标路径字符串
    sym = WORK / "symlink.txt"
    try:
        os.symlink(src_str, str(sym))
        print("  符号链接创建成功  islink:", os.path.islink(str(sym)))
        print("  readlink ->", os.readlink(str(sym)))
        print("  通过链接读到内容:", sym.read_text(encoding="utf-8"))
    except (OSError, NotImplementedError) as e:
        print("  符号链接跳过(Windows 需管理员权限或开发者模式):",
              type(e).__name__, e)


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_access()
    print()
    demo05_chmod()
    print()
    demo06_link_symlink()


if __name__ == "__main__":
    setup()
    main()
