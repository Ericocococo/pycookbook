"""importlib.metadata —— 读取已安装包的元数据

标准库。Python 3.12。
运行: python 03_metadata.py

importlib.metadata 让你查询 pip 安装的任何包的信息：
版本号、依赖、作者、入口点（CLI 命令注册）等。
数据来源是包安装时写入的 METADATA / PKG-INFO 文件，不需要导入包本身。

演示：
  ① version()：获取包版本号
  ② metadata()：读取完整包元数据（作者、主页等）
  ③ requires()：读取依赖列表
  ④ packages_distributions()：模块名 → 包名的反查
  ⑤ entry_points()：读取命令行入口点（CLI 注册信息）
  ⑥ packages()：列出所有已安装包

学习阶段：
  ①–③ version / metadata / requires → metadata_info.py
  ④–⑥ packages_distributions / entry_points / packages → metadata_discovery.py
"""
import metadata_info
import metadata_discovery


if __name__ == "__main__":
    metadata_info.main()
    metadata_discovery.main()
