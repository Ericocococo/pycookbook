"""② 问句解析：先认实体，再认意图（模板规则）。

Python 3.12 | 零依赖 | 可单独运行：python question_parser.py
"""

import re

# ============================================================
# ② 问句解析
# ============================================================

# 实体词典：问句里识别"在问哪个实体"（词表可控场景，复用 03 的词典思路）
PERSON = {"马云", "马化腾", "任正非"}
COMPANY = {"阿里巴巴", "腾讯", "华为"}
CITY = {"杭州", "深圳", "广州", "北京"}
COUNTRY = {"中国"}

# 知识点 2.1：问句两步解析 —— 先认实体，再认意图
# 第一步 认实体：问句里出现哪个词典词 → 知道"在问谁"
#   "阿里巴巴的总部在哪" → 实体：阿里巴巴
# 第二步 认意图：问句文字匹配哪类模式 → 知道"想查什么关系"
#   "总部在哪" → 查 总部位于 关系
# 两步都成功才查图；识别失败 → 诚实说答不了（不要硬编答案）

# 知识点 2.2：意图模式表 —— 规则问答的"可答问题清单"
# 每类问题 = (意图名, 正则模式, 关系, 方向)
# 方向 forward：从实体出发顺查；backward：倒查谁连到该实体
# 关系为 None 的特殊意图（如"在哪里"）：不限关系，顺查全部
INTENTS = [
    # 问总部：{公司}的总部在哪 → 顺查 总部位于
    ("查总部", r"总部(位于|在|在哪|在哪里|在哪儿)", "总部位于", "forward"),
    # 问创始人：{公司}是谁创立的 → 倒查 创始人
    ("查创始人", r"(是|由).{0,3}(谁|谁们).{0,4}(创立|创办|创建)", "创始人", "backward"),
    ("查创始人", r"(谁|谁们).{0,3}(创立|创办|创建)了", "创始人", "backward"),
    # 问创业：{人物}创立了什么 → 顺查 创始人
    ("查创业", r"(创立|创办|创建)了(什么|哪些|啥)", "创始人", "forward"),
    # 问首都：谁是中国首都 / 中国的首都是谁 → 倒查 首都Of
    ("查首都", r"首都(是)?(谁|哪里|哪)", "首都Of", "backward"),
    # 问方位：{实体}在哪里（不限关系，顺查全部 → 北京→中国、杭州→浙江）
    ("查方位", r"在哪里?|在哪儿", None, "forward"),
]


def parse_question(q: str):
    """问句解析：返回 (实体, 实体类型, 意图) 或 None"""
    # 第一步：实体识别 —— 按长度降序匹配，防短词先命中（如"华为"在"华为手机"里）
    words = sorted(PERSON | COMPANY | CITY | COUNTRY, key=len, reverse=True)
    entity = None
    for w in words:
        if w in q:
            entity = w
            break
    if not entity:
        return None, None, None

    # 第二步：意图识别 —— 逐条试模式
    for _, pattern, rel, direction in INTENTS:
        if re.search(pattern, q):
            return entity, rel, direction
    return None, None, None  # 问法不在清单里 → 答不了


def demo02_parse():
    """② 展示解析过程"""
    print("\n② 问句解析（实体 + 意图两步）")
    for q in ["阿里巴巴的总部在哪里？", "华为是谁创立的？", "马化腾创立了什么？",
              "今天的天气怎么样？"]:
        entity, rel, direction = parse_question(q)
        if rel is None:
            print(f"  问: {q}\n    → 实体={entity}, 意图=未识别")
        else:
            print(f"  问: {q}\n    → 实体={entity}, 意图={rel}({direction})")


def main():
    demo02_parse()


if __name__ == "__main__":
    main()
