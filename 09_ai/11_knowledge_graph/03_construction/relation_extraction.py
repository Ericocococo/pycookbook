"""② 关系抽取（RE）：根据触发词判断相邻实体对的关系。

Python 3.12 | 零依赖 | 可单独运行：python relation_extraction.py
关系抽取 = 实体已定位，看两个实体之间的文本说了什么；
触发词 = 连接两实体的动词/短语（如"创立了" → 创始人关系）。
"""

import re

from ner_lexicon import SAMPLE_TEXT, ner_scan

# ============================================================
# ② 关系抽取（RE）
# ============================================================

# 知识点 2.1：关系抽取任务 —— 实体间是什么关系？
# 思路：实体已定位，就看"两个实体之间的文本"说了什么
# 触发词表：动词/短语 → 关系类型。例：之间出现"创立了" → 创始人关系
# 为什么能这么判？中文句式里动作词天然夹在两个论元之间

# 知识点 2.2：方向判断 —— 关系有方向，触发词位置定方向
# 正向句式：人物 创立了 公司        → (人物, 创始人, 公司)
# 反向句式：公司 由 人物 创立        → 仍是 (人物, 创始人, 公司)
# 所以看触发词的同时还要注意：人物在公司前=正向，公司在前=被动词倒装
# 教学简化：给"由...创立"类句式单独做反向处理，不做完整句法分析

TRIGGER_FOUNDER = r"创立|创办|创建|是.{0,4}创始人"   # 触发词：创始人关系
TRIGGER_HQ = r"总部位于|总部在"                     # 触发词：总部关系


def extract_relations(text: str, entities):
    """对相邻实体对做关系判断，返回三元组列表"""
    triples = []

    # 只检查"紧挨着"的实体对：前一个结束到后一个开始之间留短空隙
    # 空隙太长多半是两句话，不是同一件事（阈值 6 字）
    for i in range(len(entities) - 1):
        e1 = entities[i]
        e2 = entities[i + 1]
        gap = text[e1[1]:e2[0]]      # e1 结束 → e2 开始 的中间文本
        if len(gap) > 6:             # 间隔太长，跳过（跨句子）
            continue
        if re.search(r"[。！？；]", gap):  # 中间有断句标点 = 不是同一句，跳过
            continue

        # 从 e1 起点往后多看几字（覆盖"华为由任正非创立"触发词在 e2 之后的句式）
        window = text[e1[0]:min(e2[1] + 3, len(text))]

        # 场景 A：人物 → 公司（"马云 创立了 阿里巴巴"）
        if e1[3] == "人物" and e2[3] == "公司" and re.search(TRIGGER_FOUNDER, window):
            triples.append((e1[2], "创始人", e2[2]))
        # 场景 B：公司 → 人物（"华为 由 任正非 创立"——动作倒装，方向要换过来）
        elif (e1[3] == "公司" and e2[3] == "人物"
                and re.search(r"由" + r".{0,4}" + r"(创立|创办|创建)", window)):
            triples.append((e2[2], "创始人", e1[2]))
        # 场景 C：公司 → 城市（"阿里巴巴 总部位于 杭州"）
        elif e1[3] == "公司" and e2[3] == "城市" and re.search(TRIGGER_HQ, gap):
            triples.append((e1[2], "总部位于", e2[2]))

    # 去重（同一对实体可能被两个模式同时命中）
    return list(dict.fromkeys(triples))


def demo02_relation(text, entities):
    """② 关系抽取"""
    print("\n② 触发词关系抽取")
    triples = extract_relations(text, entities)
    for head, rel, tail in triples:
        print(f"  ({head}, {rel}, {tail})")
    return triples


def main():
    text = SAMPLE_TEXT
    entities = ner_scan(text)
    demo02_relation(text, entities)


if __name__ == "__main__":
    main()
