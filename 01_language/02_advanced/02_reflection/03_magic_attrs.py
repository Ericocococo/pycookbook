"""反射 —— __getattr__ / __getattribute__ / __setattr__ / __delattr__

Python 3.12。
运行: python 03_magic_attrs.py

这四个魔法方法让你控制"属性访问"这件事本身的行为，
是实现代理、懒加载、ORM-like API、只读对象的基础手段。

关键区别：
  __getattr__        仅在"找不到属性"时触发（兜底钩子）
  __getattribute__   每次属性访问都触发（必须小心无限递归）
  __setattr__        每次属性赋值都触发
  __delattr__        每次 del obj.attr 都触发

演示：
  ① __getattr__：懒加载 / 属性代理
  ② __getattr__ vs __getattribute__：触发时机对比
  ③ __setattr__：拦截赋值（类型校验 / 只读保护）
  ④ __delattr__：拦截删除
  ⑤ 综合场景 A：属性代理（把访问转发给内部对象）
  ⑥ 综合场景 B：点号访问的 dict（类 JavaScript 风格）
"""

# 阶段模块：①② 在 magic_getattr.py，③④ 在 magic_set_delattr.py，⑤⑥ 在 magic_proxy.py
import magic_getattr
import magic_set_delattr
import magic_proxy


if __name__ == "__main__":
    magic_getattr.main()
    magic_set_delattr.main()
    magic_proxy.main()
