"""字符串编码 —— 乱码原因排查与实际场景

Python 3.12。
运行: python encode_practical.py

演示：
  ④ 乱码的原因与排查
  ⑤ 实际场景：文件读写编码 / 网络数据处理
"""


def demo04_garbled():
    """④ 乱码的原因与排查

    乱码 = 用错误的编码解码。
    最常见：用 gbk 编码的文件，用 utf-8 解码（或反之）。
    """
    print("\n④ 乱码原因")

    s = "你好世界"

    # 用 gbk 编码
    b_gbk = s.encode("gbk")
    print("  gbk 编码:", b_gbk)

    # 误用 utf-8 解码 → 乱码（或报错）
    try:
        garbled = b_gbk.decode("utf-8")
        print("  误用 utf-8 解码:", garbled)
    except UnicodeDecodeError as e:
        print("  误用 utf-8 解码 → 报错:", e)

    # 用 latin-1 解码（不会报错，但是乱码）
    garbled2 = b_gbk.decode("latin-1")
    print("  误用 latin-1 解码:", repr(garbled2))   # 乱码字符

    # 排查步骤：找到原始编码，用正确编码解码
    s_correct = b_gbk.decode("gbk")
    print("  正确 gbk 解码:", s_correct)

    # 实用：chardet 库自动检测编码（需安装）
    print("\n  排查乱码流程:")
    print("    1. 确认数据来源（文件/接口/数据库）的编码")
    print("    2. 用正确编码 decode")
    print("    3. 实在不知道：pip install chardet，用 chardet.detect(bytes) 检测")


def demo05_practical():
    """⑤ 实际场景

    场景一：读写文件指定编码
    场景二：处理网络请求返回的字节数据
    场景三：十六进制字节串与 bytes 互转
    """
    print("\n⑤ 实际场景")

    # 场景一：文件读写指定编码
    import tempfile, os
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                     suffix=".txt", delete=False) as f:
        f.write("你好，世界\n")
        tmp_path = f.name

    with open(tmp_path, encoding="utf-8") as f:
        content = f.read()
    print("  文件读写:", repr(content.strip()))
    os.unlink(tmp_path)

    # 场景二：网络数据（bytes）→ str
    raw_response = b'{"name": "\xe4\xb8\xad\xe6\x96\x87"}'  # utf-8 编码的 JSON
    text = raw_response.decode("utf-8")
    import json
    data = json.loads(text)
    print("  网络数据解码:", data)

    # 场景三：hex 字符串 ↔ bytes
    b = b"\xde\xad\xbe\xef"
    hex_str = b.hex()                      # 'deadbeef'
    print("  bytes → hex:", hex_str)
    b2 = bytes.fromhex(hex_str)            # bytes.fromhex('deadbeef')
    print("  hex → bytes:", b2)
    print("  还原一致:", b == b2)


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_garbled()
    demo05_practical()


if __name__ == "__main__":
    main()
