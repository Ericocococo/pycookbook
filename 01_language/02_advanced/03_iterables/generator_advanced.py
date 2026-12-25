"""生成器函数 —— 进阶：throw / close / 惰性数据管道

Python 3.12。运行: python generator_advanced.py
入口 02_generator_func.py 按原顺序调用本模块 main()。

演示：
  ④ throw()：向生成器注入异常
  ⑤ close()：提前终止生成器
  ⑥ 实际场景：惰性数据管道
"""


# ---------------------------------------------------------------------------
# ④ throw()：注入异常
# ---------------------------------------------------------------------------

def safe_gen():
    """能捕获外部注入异常的生成器"""
    try:
        while True:
            yield "running"
    except ValueError as e:
        yield f"捕获了异常: {e}"


def demo04_throw():
    """④ throw()：从外部向生成器注入异常"""
    print("\n④ throw() 注入异常")

    g = safe_gen()
    print(" ", next(g))                  # running
    print(" ", next(g))                  # running
    # 向生成器内部注入 ValueError
    print(" ", g.throw(ValueError, "出错了"))   # 捕获了异常: 出错了


# ---------------------------------------------------------------------------
# ⑤ close()：提前终止
# ---------------------------------------------------------------------------

def resource_gen():
    """模拟带资源的生成器，close 时触发 GeneratorExit"""
    print("  [gen] 资源打开")
    try:
        for i in range(100):
            yield i
    finally:
        # GeneratorExit 会传入 finally，确保清理代码运行
        print("  [gen] 资源释放（finally 保证执行）")


def demo05_close():
    """⑤ close()：提前终止，finally 保证清理"""
    print("\n⑤ close() 提前终止")

    g = resource_gen()
    print("  取前 3 个:")
    for i, val in enumerate(g):
        print(f"  {val}", end="  ")
        if i == 2:
            break
    print()
    g.close()                            # 触发 GeneratorExit → finally


# ---------------------------------------------------------------------------
# ⑥ 实际场景：惰性数据管道
# ---------------------------------------------------------------------------

def read_lines(text: str):
    """模拟逐行读取（实际可换成 open(file)）"""
    for line in text.splitlines():
        yield line


def strip_comments(lines):
    """过滤掉注释行（# 开头）和空行"""
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            yield stripped


def parse_kv(lines):
    """把 key=value 行解析为 (key, value) 元组"""
    for line in lines:
        if "=" in line:
            key, _, val = line.partition("=")
            yield key.strip(), val.strip()


def demo06_pipeline():
    """⑥ 管道：多个生成器串联，零中间列表"""
    print("\n⑥ 惰性数据管道")

    config_text = """
# 数据库配置
host = localhost
port = 5432
# 认证
user = admin
password = secret

debug = true
"""

    # 三个生成器首尾相接——数据一行一行流过，不产生中间列表
    lines = read_lines(config_text)
    cleaned = strip_comments(lines)
    parsed = parse_kv(cleaned)

    for key, value in parsed:
        print(f"  {key!r:12s} = {value!r}")


def main():
    demo04_throw()
    demo05_close()
    demo06_pipeline()


if __name__ == "__main__":
    main()
