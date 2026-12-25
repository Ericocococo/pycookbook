"""① 实体识别（NER）：词典扫描找出文本里的实体。

Python 3.12 | 零依赖 | 可单独运行：python ner_lexicon.py
词典法 = 维护每个类型的词表，在文本里扫描匹配，最简单直接的 NER；
适用封闭领域（公司名录、产品名单）——词表可控、效果稳定，新词需要人工加词。
"""

import re

# ============================================================
# ① 实体识别（NER）
# ============================================================

# 知识点 1.1：NER 任务 —— 找出"谁、哪个公司、哪个城市"
# 词典法 = 维护每个类型的词表，在文本里扫描匹配，最简单直接的 NER
# 适用场景：封闭领域（公司名录、产品名单）——词表可控，效果稳定
# 局限：新词出现就要人工加词（对比：机器学习 NER 能自动泛化）

PERSON = {"马云", "马化腾", "任正非"}          # 人物词典
COMPANY = {"阿里巴巴", "腾讯", "华为"}         # 公司词典
CITY = {"杭州", "深圳", "广州", "北京"}         # 城市词典

# 词表转成 (词→类型) 总表，一个字典统一管理三类
LEXICON = [(w, "人物") for w in PERSON] + \
          [(w, "公司") for w in COMPANY] + \
          [(w, "城市") for w in CITY]

# 文本里每个实体类型都要能抽出来（人物/公司/城市）
# 演示文本由关系抽取与流水线共用，保证三个阶段看的是同一句话
SAMPLE_TEXT = ("马云创立了阿里巴巴，马化腾创办了腾讯，"
               "华为由任正非创立。阿里巴巴总部位于杭州，腾讯总部在深圳。")


def ner_scan(text: str):
    """词典扫描：返回实体列表 [(起始位置, 结束位置, 词, 类型)]"""
    entities = []
    for word, etype in LEXICON:
        # finditer 找词在文本里的每次出现（带位置）
        for m in re.finditer(re.escape(word), text):
            entities.append((m.start(), m.end(), word, etype))
    # 按位置排序：后面的"关系抽取"要看实体先后顺序
    entities.sort(key=lambda x: x[0])
    return entities


def demo01_ner():
    """① 实体识别"""
    print("① 词典 NER：扫描文本找出实体")

    text = SAMPLE_TEXT
    print(f"  原文: {text}")

    ents = ner_scan(text)
    for start, end, word, etype in ents:
        print(f"  [{start:2d}:{end:2d}] {word}  ← {etype}")
    return text, ents


def main():
    demo01_ner()


if __name__ == "__main__":
    main()
