"""上下文管理协议阶段 3 —— 嵌套 with 与数据库事务

Python 3.12。
运行: python protocol_patterns.py
（由 01_protocol.py 按顺序调用；也可单独运行）

演示：
  ⑤ 嵌套 with 与多变量 with
  ⑥ 实际场景：数据库事务管理器
"""


# ---------------------------------------------------------------------------
# ⑤ 嵌套 with 与多变量 with
# ---------------------------------------------------------------------------

def demo05_nesting():
    """⑤ 嵌套 with 与多变量 with（Python 3.1+ 支持）"""
    print("\n⑤ 嵌套 with")

    import tempfile, os

    # 两种等价写法：
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".a") as f1, \
         tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".b") as f2:
        f1.write("A")
        f2.write("B")
        p1, p2 = f1.name, f2.name

    print(f"  f1.closed={f1.closed}, f2.closed={f2.closed}")
    os.unlink(p1); os.unlink(p2)

    # Python 3.10+ 括号形式（更易读）
    # with (
    #     open("a.txt") as f1,
    #     open("b.txt") as f2,
    # ):
    #     ...


# ---------------------------------------------------------------------------
# ⑥ 实际场景：数据库事务
# ---------------------------------------------------------------------------

class FakeConnection:
    """模拟数据库连接"""
    def __init__(self, name: str):
        self.name = name
        self._committed = False

    def execute(self, sql: str):
        print(f"  [DB:{self.name}] EXEC: {sql}")

    def commit(self):
        self._committed = True
        print(f"  [DB:{self.name}] COMMIT")

    def rollback(self):
        print(f"  [DB:{self.name}] ROLLBACK")

    def close(self):
        print(f"  [DB:{self.name}] CLOSE")


class Transaction:
    """事务上下文管理器：成功则 commit，失败则 rollback"""

    def __init__(self, conn: FakeConnection):
        self._conn = conn

    def __enter__(self) -> FakeConnection:
        print(f"  [Tx] 开始事务")
        return self._conn

    def __exit__(self, exc_type, exc_val, tb):
        if exc_type is None:
            self._conn.commit()
        else:
            self._conn.rollback()
            print(f"  [Tx] 因 {exc_type.__name__} 回滚")
        self._conn.close()
        return False


def demo06_transaction():
    """⑥ 实际场景：数据库事务"""
    print("\n⑥ 数据库事务")

    print("  --- 成功路径 ---")
    conn = FakeConnection("main")
    with Transaction(conn) as c:
        c.execute("INSERT INTO orders VALUES (1, 100)")
        c.execute("UPDATE inventory SET qty = qty - 1")

    print("  --- 失败回滚 ---")
    conn2 = FakeConnection("main")
    try:
        with Transaction(conn2) as c:
            c.execute("INSERT INTO orders VALUES (2, 200)")
            raise RuntimeError("库存不足")     # 模拟业务异常
    except RuntimeError as e:
        print(f"  外部捕获: {e}")


def main():
    demo05_nesting()
    demo06_transaction()


if __name__ == "__main__":
    main()
