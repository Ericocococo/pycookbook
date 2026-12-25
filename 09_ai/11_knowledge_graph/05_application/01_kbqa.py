"""KBQA 演示 —— 自然语言问句 → 图查询 → 答案

Python 3.12 | 零依赖 | 运行：python 01_kbqa.py
演示：给定小知识图谱，解析"总部在哪/谁创立的/创立了什么"三类问句并回答
术语：KBQA=Knowledge Base Question Answering，知识库问答；
      模板匹配=正则识别问句意图(在问"关系")，再结合词典找出实体

关联学习：图谱数据沿用 03_construction 的规则抽取结果（文本→三元组）

阶段模块（均可单独运行）：
    kb_graph.py        ① 准备：小知识图谱 + 实体词典
    question_parser.py ② 问句解析（实体 + 意图）
    qa_engine.py       ③ 图查询 + 答案组装（多跳增强）
"""

from kb_graph import demo01_build_graph
from qa_engine import demo03_qa
from question_parser import demo02_parse


def main():
    graph = demo01_build_graph()
    demo02_parse()
    demo03_qa(graph)


if __name__ == "__main__":
    main()
