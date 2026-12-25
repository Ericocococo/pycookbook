"""③ 组装流水线：NER → RE → 建图，并展示规则法的局限。

Python 3.12 | 依赖：networkx | 可单独运行：python graph_pipeline.py
"""

import networkx as nx

from ner_lexicon import SAMPLE_TEXT, ner_scan
from relation_extraction import extract_relations

# ============================================================
# ③ 组装流水线
# ============================================================

# 知识点 3.1：流水线 —— NER → RE → 建图，一键从文本到图谱
# 两个步骤的输出正好接上：NER 出实体，RE 出三元组，三元组直接喂图

# 知识点 3.2：规则法的局限 —— 为什么真实项目要换 LLM
# ① 漏抽：句子变个说法（"阿里1999年起步"）词典和触发词就抓瞎
# ② 误抽：词典撞名（"华为手机"里华为是产品线不是公司实体）
# ③ 词表维护成本：新公司/新句式都要人工补
# 大模型抽取 = 把文本 + 目标结构(schema) 丢给 LLM，让它直接返回 JSON
# 三元组，零规则、能泛化 —— 现代主流做法（演示见 05_application/GraphRAG.md）

def demo03_pipeline(text):
    """③ 完整流水线 + 规则法局限展示"""
    print("\n③ 流水线：文本 → 三元组 → 图谱")

    entities = ner_scan(text)
    triples = extract_relations(text, entities)

    g = nx.DiGraph()
    for head, rel, tail in triples:
        g.add_edge(head, tail, relation=rel)

    print(f"  实体 {g.number_of_nodes()} 个, 三元组 {g.number_of_edges()} 条")
    for head, tail in g.edges:
        print(f"    ({head}) --[{g[head][tail]['relation']}]--> ({tail})")

    # 局限演示：换个说法就漏抽 —— "张勇担任阿里巴巴CEO" 无触发词
    text2 = "张勇担任阿里巴巴CEO。"
    ents2 = ner_scan(text2)  # 注意：张勇不在词典里 → 实体都抽不到
    trips2 = extract_relations(text2, ents2)
    print(f"\n  局限演示: “{text2}”")
    print(f"    NER 结果: {[e[2] for e in ents2] or '空（张勇不在词典中）'}")
    print(f"    三元组: {trips2 or '空（无触发词命中）'}")
    print("    → 新实体靠词典、新句式靠模板，这就是规则法的天花板")


def main():
    demo03_pipeline(SAMPLE_TEXT)


if __name__ == "__main__":
    main()
