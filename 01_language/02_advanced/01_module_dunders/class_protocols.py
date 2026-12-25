"""dunder 属性 —— 类级（比较与容器协议）：__eq__ / __lt__ / __hash__ / __bool__ / __getitem__ 等

Python 3.12。运行: python class_protocols.py
入口 02_class.py 按原顺序调用本模块 main()。

演示：
  ③ 比较/哈希：__eq__ / __lt__ / __hash__ / __bool__
  ④ 容器模拟：__getitem__ / __setitem__ / __iter__ / __contains__
"""


# ---------------------------------------------------------------------------
# ③ __eq__ / __lt__ / __hash__ / __bool__
# ---------------------------------------------------------------------------

def demo03_comparison():
    """③ __eq__ / __hash__ / __bool__ / __len__ —— 比较与真假判断"""
    print("\n③ 比较 / 哈希 / 真假")

    class Person:
        def __init__(self, name: str, age: int):
            self.name, self.age = name, age

        def __eq__(self, other):
            """== 运算符，定义"相等"的含义"""
            if not isinstance(other, Person):
                return NotImplemented
            return self.name == other.name and self.age == other.age

        def __hash__(self):
            """hash(obj) 返回哈希值，放到 set/dict key 的先决条件"""
            return hash((self.name, self.age))

        def __lt__(self, other):
            """< 运算符，仅此一个即可让 sorted() 工作"""
            if not isinstance(other, Person):
                return NotImplemented
            return self.age < other.age

        def __repr__(self):
            return f"Person({self.name!r}, {self.age})"

    a = Person("Alice", 30)
    b = Person("Alice", 30)
    c = Person("Bob", 25)

    print(f"  a == b: {a == b}")
    print(f"  a == c: {a == c}")
    print(f"  hash(a): {hash(a)}")
    print(f"  sorted([a, c]): {sorted([a, c])}")

    # __bool__ / __len__ —— if obj / bool(obj)
    class Basket:
        def __init__(self): self.items: list[str] = []

        def __len__(self): return len(self.items)

        def __bool__(self): return len(self.items) > 0       # 优先于 __len__

    basket = Basket()
    print(f"  空篮子 bool: {bool(basket)}")


# ---------------------------------------------------------------------------
# ④ __getitem__ / __setitem__ / __iter__ / __contains__
# ---------------------------------------------------------------------------

def demo04_container():
    """④ 容器模拟：让自定义类像 list/dict 一样用 []、for、in"""
    print("\n④ 容器模拟")

    class Shelf:
        """模拟一个只读书架，用 [] 取值，for 遍历，in 查找"""

        def __init__(self, books: list[str]):
            self._books = books

        def __getitem__(self, idx: int) -> str:
            """obj[i] 取值"""
            return self._books[idx]

        def __len__(self):
            return len(self._books)

        def __contains__(self, item: str) -> bool:
            """item in obj"""
            return item in self._books

        def __iter__(self):
            """for item in obj"""
            return iter(self._books)

        def __repr__(self):
            return f"Shelf({self._books})"

    shelf = Shelf(["Python", "Rust", "Go"])
    print(f"  shelf[0]: {shelf[0]}")
    print(f"  'Go' in shelf: {'Go' in shelf}")
    print(f"  for x in shelf: ", end="")
    for book in shelf:
        print(book, end=" ")
    print()


def main():
    demo03_comparison()
    demo04_container()


if __name__ == "__main__":
    main()
