"""os.path —— 字符串路径函数

标准库,无需安装,Python 3.12。运行: python 01_path.py

os.path 与 pathlib 的分工:
  os.path  —— 函数式,字符串输入/输出,维护旧代码或需要纯 str 路径时使用
  pathlib  —— 面向对象封装,推荐新代码使用(见 02_pathlib)

本文件只演示 os.path 独有的字符串函数;不重复 pathlib 的 OOP 操作。

生成物放脚本旁 data/ 目录(已被 .gitignore 忽略),运行时清空重建。

学习阶段：
  ① join / split / dirname / basename / splitext / splitdrive → path_basics.py
  ② 路径谓词 / ③ 规范化 / ④ 大小时间 / ⑤ 公共路径 → path_query.py

当前入口仅启用 ①（其余阶段默认注释，可按需取消注释或单独运行模块）。
"""
import path_basics
import path_query


if __name__ == "__main__":
    path_basics.main()
    # 其余阶段默认注释，需要时取消注释：
    # print()
    # path_query.main()
    # print("\n产物已生成在:", path_basics.WORK)
