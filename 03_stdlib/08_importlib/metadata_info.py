"""importlib.metadata 基础 —— 包版本、元数据、依赖列表

标准库。Python 3.12。
运行: python metadata_info.py
（由 03_metadata.py 按顺序调用；也可单独运行）

演示：
  ① version()：获取包版本号
  ② metadata()：读取完整包元数据（作者、主页等）
  ③ requires()：读取依赖列表
"""
import importlib.metadata as meta


def demo01_version():
    """① version()：最常用的操作

    直接返回版本字符串，包名大小写不敏感。
    包不存在时抛 PackageNotFoundError。
    """
    print("① 包版本")

    # 查询标准库附带/几乎肯定安装的包
    for pkg in ["pip", "setuptools"]:
        try:
            v = meta.version(pkg)
            print(f"  {pkg}: {v}")
        except meta.PackageNotFoundError:
            print(f"  {pkg}: 未安装")

    # 在代码里做版本兼容判断
    try:
        pip_ver = meta.version("pip")
        major = int(pip_ver.split(".")[0])
        print(f"  pip 主版本号: {major}")
        if major >= 21:
            print("  pip >= 21，支持 --dry-run 标志")
    except meta.PackageNotFoundError:
        pass


def demo02_metadata():
    """② metadata()：读取完整包信息

    返回类字典对象（email.message.Message），
    字段名对应 PEP 566 / PEP 643 的 METADATA 字段。

    常用字段：
      Name, Version, Summary, Home-page, Author, License, Requires-Python
    """
    print("\n② 完整元数据")

    try:
        m = meta.metadata("pip")
        fields = ["Name", "Version", "Summary", "Author-email", "Requires-Python"]
        for field in fields:
            val = m[field]
            if val:
                print(f"  {field}: {val}")
    except meta.PackageNotFoundError:
        print("  pip 未安装，跳过")


def demo03_requires():
    """③ requires()：依赖列表

    返回 PEP 508 格式的依赖字符串列表，每条形如：
      "requests>=2.28"
      "urllib3 ; extra == 'security'"
      "pytest ; extra == 'dev'"

    术语：
      extra       可选依赖分组，pip install pkg[dev] 时才安装带 extra 标记的依赖
      marker      环境标记，如 "python_version < '3.8'"，描述依赖生效的条件
    """
    print("\n③ 依赖列表")

    for pkg in ["pip", "setuptools"]:
        try:
            deps = meta.requires(pkg)
            if deps:
                print(f"  {pkg} 的依赖（前 5 条）:")
                for dep in deps[:5]:
                    print(f"    {dep}")
                if len(deps) > 5:
                    print(f"    ...共 {len(deps)} 条")
            else:
                print(f"  {pkg}: 无依赖")
        except meta.PackageNotFoundError:
            print(f"  {pkg}: 未安装")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_version()
    demo02_metadata()
    demo03_requires()


if __name__ == "__main__":
    main()
