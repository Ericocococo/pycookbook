"""dunder 属性 —— 模块级：__file__ / __name__ / __doc__ / __all__ / __version__ 等

dunder = double underscore，Python 约定的特殊名称前后各两个下划线。
Python 3.12。运行: python 01_module.py

演示：
  ① __file__：当前文件路径，常配合 pathlib 定位资源
  ② __name__：直接运行时为 '__main__'，被 import 时为模块名
  ③ __doc__：模块/函数/类的 docstring
  ④ __package__ / __spec__：包信息（顶层脚本两者均为 None）
  ⑤ __dict__：模块的全局命名空间字典
  ⑥ __cached__：.pyc 字节码缓存路径
  ⑦ __all__ / __version__ / __author__：约定俗成的元数据
  ⑧ __builtins__ / __loader__ / __annotations__：其他模块级属性
"""

# 阶段模块：①②③④ 在 module_identity.py，⑤⑥⑦⑧ 在 module_metadata.py
import module_identity
import module_metadata


if __name__ == "__main__":
    module_identity.main()
    module_metadata.main()
