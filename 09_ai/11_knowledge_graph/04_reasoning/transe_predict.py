"""③ 推理：用学到的向量补全知识（链接预测 + 逆向补头）。

Python 3.12 | 依赖：numpy | 可单独运行：python transe_predict.py
单独运行会完整执行数据准备与训练，再展示推理结果。
"""

import numpy as np

from graph_data import demo01_prepare
from transe_train import demo02_train

# ============================================================
# ③ 推理：用学到的向量补全知识
# ============================================================

# 知识点 3.1：链接预测 —— 向量推理的落地方式
# 问"X 的 CEO 是谁？"→ 取 head=X 的向量，加关系 CEO 的向量，
# 遍历所有实体找 h + r 最接近谁（距离最小），最近的那个就是答案
# 把 h + r 当作"理想答案向量"，和所有候选实体向量比距离 → 排序出答案
# 补头方向同理：t - r 当作"理想头向量"（详见下面的 predict_rev）

# 知识点 3.2：逆向预测 —— 补头与补尾对称
# 正问 h + r ≈ t，反用 t - r ≈ h，同一套向量两种问法都能答

def predict_rev(tail, rel, id2ent, entity_vec, rel_vec, e_idx, r_idx, topk=3):
    """逆向预测头实体：t - r 理想向量找最近实体"""
    target = entity_vec[e_idx[tail]] - rel_vec[r_idx[rel]]
    dists = np.linalg.norm(entity_vec - target, axis=1)
    order = np.argsort(dists)
    return [(id2ent[i], round(float(dists[i]), 3)) for i in order][:topk]


def demo03_predict(entity_vec, rel_vec, e_idx, r_idx):
    """③ 推理：链接预测"""
    print("\n③ 链接预测（图谱里没写，用向量推出来）")

    id2ent = {i: n for n, i in e_idx.items()}

    def predict(head, rel, topk=3, exclude=()):
        """给定头实体+关系，预测最可能的尾实体"""
        # h + r 理想向量 vs 全部实体向量，L2 距离（这里用 L2 更平滑易排序）
        target = entity_vec[e_idx[head]] + rel_vec[r_idx[rel]]
        dists = np.linalg.norm(entity_vec - target, axis=1)
        # 按距离升序取前 topk 个
        # exclude 排除已知答案和头实体自身（h+r 离自己最近是退化答案，没意义）
        order = np.argsort(dists)
        return [(id2ent[i], round(float(dists[i]), 3)) for i in order
                if id2ent[i] not in {head} | set(exclude)][:topk]

    # 案例 1：补全缺失知识 —— (北京, 属于, ?)
    # 训练集从没出现过这个三元组，全靠"北京首都Of中国"和"各省属于中国"推断
    print("  (北京, 属于, ?)       → 候选:", predict("北京", "属于"))

    # 案例 2：总部推理 —— 华为 总部位于 ?（深圳在训练集里出现过，验证记忆）
    print("  (华为, 总部位于, ?)   → 候选:", predict("华为", "总部位于"))

    # 案例 3：组合推理 —— 马云 创始人 蚂蚁集团已知，问 马云 创始人 还创建过谁？
    # 训练里马云只有两条创始人边；模型应推"还创建了和阿里同省的公司"（较难，看结果）
    print("  (马云, 创始人, ?)     → 候选:",
          predict("马云", "创始人", exclude={"阿里巴巴", "蚂蚁集团"}))

    # 案例 4：逆向补头 —— 谁是 中国的首都？t - r 反推 h
    print("  (?, 首都Of, 中国)     → 候选:",
          predict_rev("中国", "首都Of", id2ent, entity_vec, rel_vec, e_idx, r_idx))


def main():
    e_idx, r_idx = demo01_prepare()
    e_vec, r_vec = demo02_train(e_idx, r_idx)
    demo03_predict(e_vec, r_vec, e_idx, r_idx)


if __name__ == "__main__":
    main()
