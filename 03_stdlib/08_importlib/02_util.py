"""importlib.util —— 模块检查与从任意路径加载

标准库。Python 3.12。
运行: python 02_util.py

importlib.util 提供底层工具，不直接执行导入，而是给你：
  - 查找模块规格（知道它在哪、怎么加载，但不真的导入）
  - 从文件系统任意路径加载 .py 文件（无需修改 sys.path）

演示：
  ① find_spec：检查模块/包是否存在
  ② spec_from_file_location + module_from_spec + exec_module：从路径加载模块
  ③ 加载后注册到 sys.modules：让其他代码也能用
  ④ 实际场景：插件发现——扫描目录，加载所有 .py 文件

学习阶段：
  ①–② find_spec / 从路径加载 → util_find_load.py
  ③–④ 注册 sys.modules / 插件目录扫描 → util_plugins.py
"""
import util_find_load
import util_plugins


if __name__ == "__main__":
    util_find_load.main()
    util_plugins.main()
