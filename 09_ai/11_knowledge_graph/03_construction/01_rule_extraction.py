"""规则抽取流水线 —— 从文本抽三元组（词典 NER + 触发词关系抽取）

Python 3.12 | 零依赖 | 运行：python 01_rule_extraction.py
演示：中文一句话文本 → 实体识别 → 关系判断 → 三元组 → 组装成图
术语：NER=Named Entity Recognition，命名实体识别，从文本找"人/公司/城市"类实体；
      RE=Relation Extraction，关系抽取，判断实体之间是什么关系；
      触发词=连接两个实体的动词（如"创立了"→ 创始人关系），是规则抽取的判断依据

阶段模块（均可单独运行）：
    ner_lexicon.py         ① 实体识别（词典 NER）
    relation_extraction.py ② 关系抽取（触发词 RE）
    graph_pipeline.py      ③ 组装流水线 + 规则法局限
"""

from graph_pipeline import demo03_pipeline
from ner_lexicon import demo01_ner
from relation_extraction import demo02_relation


def main():
    text, ents = demo01_ner()
    demo02_relation(text, ents)
    demo03_pipeline(text)


if __name__ == "__main__":
    main()
