"""① 准备：小知识图谱 + 实体词典。

Python 3.12 | 依赖：networkx | 可单独运行：python kb_graph.py
图谱数据沿用 03_construction 的规则抽取结果（文本 → 三元组）。
"""

import networkx as nx

# ============================================================
# ① 准备：图谱 + 词典
# ============================================================

# 知识点 1.1：QA 的前提是"知识库里确实有答案"
# 下面三元组可以理解为 03_construction 规则抽取跑出来的结果入库：
# 文本 "马云创立了阿里巴巴…总部位于杭州" → 这些三元组
TRIPLES = [
    ("马云", "创始人", "阿里巴巴"),
    ("马化腾", "创始人", "腾讯"),
    ("任正非", "创始人", "华为"),
    ("阿里巴巴", "总部位于", "杭州"),
    ("腾讯", "总部位于", "深圳"),
    ("华为", "总部位于", "深圳"),
    ("杭州", "属于", "浙江"),
    ("深圳", "属于", "广东"),
    ("北京", "首都Of", "中国"),
]


def demo01_build_graph():
    """① 建图"""
    print("① 知识图谱（来自文本抽取的 9 条三元组）")
    g = nx.DiGraph()
    for head, rel, tail in TRIPLES:
        g.add_edge(head, tail, relation=rel)
    for head, tail in g.edges:
        print(f"    ({head}) --[{g[head][tail]['relation']}]--> ({tail})")
    return g


def main():
    demo01_build_graph()


if __name__ == "__main__":
    main()
