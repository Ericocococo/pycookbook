"""typing 高级 —— 泛型（TypeVar / Generic）、Protocol 结构子类型

Python 3.12。
运行: python 03_generics_protocol.py
类型检查: pyright 03_generics_protocol.py

演示：
  ① 泛型函数：TypeVar 让参数和返回值类型自动关联
  ② 多 TypeVar：多个独立的泛型参数，各自推断互不干扰
  ③ 泛型类：Generic[T] 让类的所有方法共享同一个类型参数
  ④ Bound TypeVar：限制泛型只能是某类型或其子类
  ⑤ Protocol：按结构匹配，不需要显式继承（鸭子类型）
  ⑥ 标准库 Protocol：Sequence、Iterable、Callable
  ⑦ Iterator[T]：标注生成器的 yield 类型

学习阶段：
  ①–④ 泛型函数 / 多 TypeVar / 泛型类 / Bound → typing_generics.py
  ⑤–⑦ Protocol / 标准库 Protocol / Iterator[T] → typing_protocol.py
"""
import typing_generics
import typing_protocol


if __name__ == "__main__":
    typing_generics.main()
    typing_protocol.main()
