"""反射 —— getattr / setattr / delattr / hasattr 四件套

Python 3.12。
运行: python 01_getattr_family.py

普通属性访问：obj.name（编译时确定）
反射属性访问：getattr(obj, "name")（运行时字符串决定）

两者在语义上完全等价，反射的价值在于属性名可以是变量、配置、用户输入。

演示：
  ① getattr：基础读取，以及 default 参数（最重要）
  ② setattr：动态写入属性
  ③ delattr：动态删除属性
  ④ hasattr：检查属性是否存在（以及为什么它不可靠）
  ⑤ 实际场景 A：命令分发器（根据字符串名称调用方法）
  ⑥ 实际场景 B：字典 → 对象属性映射
"""

# 阶段模块：①②③ 在 getattr_basic.py，④⑤⑥ 在 getattr_usage.py
import getattr_basic
import getattr_usage


if __name__ == "__main__":
    getattr_basic.main()
    getattr_usage.main()
