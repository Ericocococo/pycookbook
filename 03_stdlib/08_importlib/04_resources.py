"""importlib.resources —— 访问包内嵌资源文件

标准库。Python 3.12。
运行: python 04_resources.py

传统方式用 __file__ 拼路径来读取包内数据文件：
  data_path = Path(__file__).parent / "data" / "config.json"

这在本地开发可以，但打包成 wheel / zip / 冻结可执行文件（PyInstaller）后，
__file__ 可能不存在或路径错误。

importlib.resources 是官方标准方式，在所有场景下都能正确找到文件。

演示目录结构：
  _demo_pkg/
    __init__.py
    data/
      __init__.py   ← 让 data 成为子包，resources 才能访问
      config.json
      words.txt

演示：
  ① files()：获取资源路径对象（推荐，Python 3.9+）
  ② 读取文本文件
  ③ 读取二进制文件
  ④ 列出资源目录内容
  ⑤ as_file()：把资源导出为临时实体文件（兼容需要路径的第三方库）
  ⑥ 与 __file__ 拼路径的对比

学习阶段：
  ①–③ files() / 读取文本 / 读取二进制 → resources_files.py
  ④–⑥ 列出目录 / as_file / 与 __file__ 对比 → resources_advanced.py
"""
import resources_files
import resources_advanced


if __name__ == "__main__":
    resources_files.main()
    resources_advanced.main()
