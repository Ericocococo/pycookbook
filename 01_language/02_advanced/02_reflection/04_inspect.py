"""反射 —— inspect 模块：深度自省

标准库。Python 3.12。
运行: python 04_inspect.py

inspect 是 getattr 家族的"重武器"版本：
  - 不只是"有没有"，而是"详细是什么"
  - 能拿到参数签名、源代码、调用栈、类继承链

演示：
  ① getmembers()：列举对象所有成员（可过滤）
  ② signature()：函数/方法的参数签名
  ③ getsource() / getsourcelines()：读取源代码
  ④ 类型判断谓词：isfunction / isclass / ismethod / isbuiltin
  ⑤ currentframe() / stack()：调用栈自省
  ⑥ 综合场景：自动生成函数的帮助文档
"""

# 阶段模块：①② 在 inspect_members.py，③④ 在 inspect_source.py，⑤⑥ 在 inspect_stack_docs.py
import inspect_members
import inspect_source
import inspect_stack_docs


if __name__ == "__main__":
    inspect_members.main()
    inspect_source.main()
    inspect_stack_docs.main()
