"""os —— 文件操作

标准库,无需安装,Python 3.12。运行: python 03_file_ops.py

涵盖:remove / unlink / rename / replace / stat / access / chmod / link / symlink
生成物放脚本旁 data/ 目录(已被 .gitignore 忽略),运行时清空重建。

⚠ Windows 下创建符号链接需要管理员权限或开发者模式,脚本会优雅跳过。

学习阶段：
  ①–③ remove / rename / stat → file_ops_basic.py
  ④–⑥ access / chmod / link / symlink → file_ops_permissions.py
"""
import file_ops_basic
import file_ops_permissions
from file_ops_basic import WORK


if __name__ == "__main__":
    file_ops_basic.setup()
    file_ops_basic.main()
    print()
    file_ops_permissions.main()
    print("\n产物已生成在:", WORK)
