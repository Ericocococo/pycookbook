"""typing 高级 —— TypeGuard、TypeIs、Overload、递归类型别名

Python 3.12。
运行: python 04_guards_overload.py
类型检查: pyright 04_guards_overload.py

演示：
  ① TypeGuard：自定义类型守卫，返回 True 时自动收窄类型
  ② TypeIs（3.13+）：比 TypeGuard 更强，False 分支也排除类型
  ③ Overload：同一个函数根据参数类型返回不同的精确类型
  ④ 实战：TypeGuard + TypedDict 校验外部 dict 结构
  ⑤ 递归类型别名：JSON = dict[str, JSON] | list[JSON] | ...

学习阶段：
  ①–③ TypeGuard / TypeIs / Overload → typing_guards.py
  ④–⑤ TypedDict + TypeGuard 实战 / 递归类型别名 → typing_practical.py
"""
import typing_guards
import typing_practical


if __name__ == "__main__":
    typing_guards.main()
    typing_practical.main()
