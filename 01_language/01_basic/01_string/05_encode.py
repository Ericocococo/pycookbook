"""字符串 —— 编码与解码

Python 3.12。
运行: python 05_encode.py

Python 3 中：
  str   = Unicode 文本（人类可读）
  bytes = 字节序列（二进制，存储/传输用）

两者通过编码互转：
  str  --encode(编码名)-->  bytes
  bytes --decode(编码名)-->  str

演示：
  ① encode / decode 基础
  ② 常见编码：utf-8 / gbk / ascii
  ③ 编码错误处理：errors 参数
  ④ 乱码的原因与排查
  ⑤ 实际场景：文件读写编码 / 网络数据处理

学习阶段：
  ①–③ 基础 / 常见编码 / errors 参数 → encode_basics.py
  ④–⑤ 乱码排查 / 实际场景 → encode_practical.py
"""
import encode_basics
import encode_practical


if __name__ == "__main__":
    encode_basics.main()
    encode_practical.main()
