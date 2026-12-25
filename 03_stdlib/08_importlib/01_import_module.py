"""importlib —— import_module 动态导入与 reload 热重载

标准库。Python 3.12。
运行: python 01_import_module.py

静态导入（import json）在源码里写死模块名，编译时确定。
动态导入在运行时才决定导入哪个模块——模块名可以是变量、配置值、用户输入。

演示：
  ① import_module：基础动态导入
  ② 相对导入：用 package 参数处理相对模块名
  ③ reload：热重载，不重启进程更新已导入的模块
  ④ 与 __import__ 对比：为什么推荐 import_module
  ⑤ 实际场景：插件加载器（根据名称列表批量导入）

学习阶段：
  ①–③ import_module / 相对导入 / reload → import_basics.py
  ④–⑤ 与 __import__ 对比 / 插件加载器 → import_plugins.py
"""
import import_basics
import import_plugins


if __name__ == "__main__":
    import_basics.main()
    import_plugins.main()
