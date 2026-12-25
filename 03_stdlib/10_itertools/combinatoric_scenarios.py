"""itertools 组合数学实战 —— 测试参数矩阵与密码枚举

Python 3.12。
运行: python combinatoric_scenarios.py（也可由 03_combinatoric.py 顺序调用）

演示：
  ⑥ 实际场景：测试用例参数矩阵
  ⑦ 实际场景：密码暴力枚举（演示用，受限字符集）
"""

import itertools


# ---------------------------------------------------------------------------
# ⑥ 实际场景：测试参数矩阵
# ---------------------------------------------------------------------------

def demo06_test_matrix():
    """⑥ 实际场景：生成测试参数矩阵（参数化测试）"""
    print("\n⑥ 测试参数矩阵")

    # 所有参数组合
    protocols = ["http", "https"]
    hosts = ["localhost", "example.com"]
    ports = [80, 443, 8080]
    timeouts = [5, 30]

    cases = list(itertools.product(protocols, hosts, ports, timeouts))
    print(f"  参数组合数: {len(cases)}")
    print(f"  前 5 个测试用例:")
    for proto, host, port, timeout in cases[:5]:
        print(f"    {proto}://{host}:{port}  timeout={timeout}s")

    # 用 combinations 生成两两功能交叉测试
    features = ["缓存", "压缩", "加密", "日志"]
    pairs = list(itertools.combinations(features, 2))
    print(f"\n  功能两两交叉测试 ({len(pairs)} 对):")
    for a, b in pairs:
        print(f"    {a} + {b}")


# ---------------------------------------------------------------------------
# ⑦ 实际场景：密码枚举（演示受限字符集）
# ---------------------------------------------------------------------------

def demo07_brute_force():
    """⑦ 枚举所有 2 位小写字母组合（演示用，不含大规模攻击）"""
    print("\n⑦ 2位字母枚举（演示）")

    charset = "abc"
    length = 2

    all_passwords = ["".join(p) for p in itertools.product(charset, repeat=length)]
    print(f"  字符集 {charset!r}，长度 {length}，共 {len(all_passwords)} 种:")
    print(f"  {all_passwords}")

    # 实际评估：26字母 × 长度8 = 26^8 ≈ 2000亿种
    # 26字母+数字+特殊字符(62) × 长度12 = 62^12 ≈ 3×10^21 种
    print(f"\n  纯小写字母长度8: {26**8:,} 种")
    print(f"  62字符长度12:    {62**12:,} 种")


def main():
    """顺序运行本阶段全部 demo"""
    demo06_test_matrix()
    demo07_brute_force()


if __name__ == "__main__":
    main()
