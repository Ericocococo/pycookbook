"""③ 图查询 + 答案组装：按意图查图并做多跳增强。

Python 3.12 | 依赖：networkx | 可单独运行：python qa_engine.py
单独运行会先建图再展示问答结果。
"""

import networkx as nx

from kb_graph import demo01_build_graph
from question_parser import parse_question

# ============================================================
# ③ 图查询 + 答案组装
# ============================================================

# 知识点 3.1：查图 —— 意图定了，查询就是 01_basics 学过的遍历
# forward：找 实体 --关系--> ?   顺着一跳（successors）
# backward：找 ? --关系--> 实体  倒着查（predecessors）
# 这步最简单：解析做好了，查询 = 已学的图遍历代码

# 知识点 3.2：答案组装 —— 顺带做"多跳增强"
# 答"阿里巴巴总部在哪"只查到杭州；连一步"杭州属于浙江"，
# 答成"杭州（浙江省）"——KBQA 的常见加分项（省/市/国家 联动）
# 多跳查询在 01_basics 知识点 2.3 出现过，这里直接复用思路

def answer_question(g: nx.DiGraph, q: str) -> str:
    """问答主函数：问句 → 答案字符串"""
    entity, rel, direction = parse_question(q)
    if not entity:
        return "  没听懂：我不认识这个问题里的实体/问法"

    # forward：顺查尾实体；backward：倒查头实体
    # rel 为 None（"在哪里"类）→ 不过滤关系，列出该方向全部连接
    if direction == "forward":
        results = [t for h, t in g.edges
                   if h == entity and (rel is None or g[h][t]["relation"] == rel)]
    else:
        results = [h for h, t in g.edges
                   if t == entity and (rel is None or g[h][t]["relation"] == rel)]

    if not results:
        if rel is None:
            return f"  抱歉，图谱里没有 {entity} 相关的连接信息"
        return f"  抱歉，图谱里没有 {entity} 的{rel}信息"

    # 多跳增强：城市答案顺带问一句"属于哪个省"
    text = "、".join(results)
    if rel == "总部位于":
        extra = []
        for city in results:
            for h, t in g.edges:
                if h == city and g[h][t]["relation"] == "属于":
                    extra.append(f"{city}（{t}）")
        text = "、".join(extra or results)
    return f"  {text}"


def demo03_qa(g: nx.DiGraph):
    """③ 问答演示"""
    print("\n③ 问答")
    for q in ["阿里巴巴的总部在哪里？", "华为是谁创立的？", "马化腾创立了什么？",
              "中国的首都是谁？", "北京在哪里？", "今天的天气怎么样？"]:
        print(f"  问: {q}")
        print(answer_question(g, q))


def main():
    graph = demo01_build_graph()
    demo03_qa(graph)


if __name__ == "__main__":
    main()
