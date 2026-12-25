"""反射 —— vars / dir / callable / type / isinstance / issubclass

Python 3.12。
运行: python 02_introspection.py

这一批内置函数都是"问对象问题"的工具：
  vars / dir     ← 有什么属性？
  type           ← 是什么类型？
  isinstance     ← 是某种类型吗？
  issubclass     ← 是某个类的子类吗？
  callable       ← 能被调用吗？

演示：
  ① vars()：看实例属性字典（__dict__）
  ② dir()：探索对象所有名称（含继承链）
  ③ type()：获取精确类型
  ④ isinstance()：类型判断（推荐方式，支持继承和联合类型）
  ⑤ issubclass()：检查类继承关系
  ⑥ callable()：判断是否可调用
  ⑦ 综合场景：运行时检查接口合规性
"""

# 阶段模块：①② 在 introspection_objects.py，③④⑤ 在 introspection_types.py，⑥⑦ 在 introspection_callable.py
import introspection_objects
import introspection_types
import introspection_callable


if __name__ == "__main__":
    introspection_objects.main()
    introspection_types.main()
    introspection_callable.main()
