"""② 训练：SGD + 负采样 + margin loss 学习实体/关系向量。

Python 3.12 | 依赖：numpy | 可单独运行：python transe_train.py
"""

import numpy as np

from graph_data import ENTITIES, RELATIONS, TRIPLES, demo01_prepare

# ============================================================
# ② 训练
# ============================================================

# 知识点 2.1：向量化 —— 实体/关系都变成 d 维向量
# 实体向量表 e[i]：第 i 行 = 第 i 个实体的向量，可理解为该实体的"语义指纹"
# 关系向量表 r[j]：第 j 行 = 第 j 个关系的向量，可理解为"平移方向"
# 初始值随机给（高斯噪声×0.1 保持小幅度），训练中逐渐学出语义

# 知识点 2.2：TransE 核心假设与评分函数
# 假设：头向量 + 关系向量 ≈ 尾向量    (h + r ≈ t)
# 评分函数 d(h, r, t) = ‖h + r - t‖₁  —— L1 距离，衡量"不满足程度"
# 分数越小 = 三元组越可能是真的；理想状态：正样本分数→0，负样本分数→大
# L1 距离（绝对值之和）比 L2 对异常值更鲁棒，是 TransE 论文的常用选择

def demo02_train(e_idx, r_idx, epochs=800, dim=16, lr=0.02, margin=1.0):
    """② 训练：SGD + 负采样 + margin loss"""
    print("\n② 训练 TransE（dim=%d, epochs=%d）" % (dim, epochs))

    rng = np.random.default_rng(0)
    # 向量矩阵：实体 n×d、关系 m×d；随机初始化后做 L2 归一化(向量长度=1)
    # 归一化防向量长度随意膨胀——长度只跟"语义距离"有关才能比较
    entity_vec = rng.normal(0, 0.1, (len(ENTITIES), dim))
    rel_vec = rng.normal(0, 0.1, (len(RELATIONS), dim))
    entity_vec /= np.linalg.norm(entity_vec, axis=1, keepdims=True)

    # 三元组转成索引三元组 (i, j, k)，训练循环里只碰数字不碰字符串
    triples = [(e_idx[h], r_idx[r], e_idx[t]) for h, r, t in TRIPLES]

    # 知识点 2.3：负采样 —— 正样本的"假兄弟"
    # 每个正样本造一个负样本：随机替换头或尾为别的实体
    # 例：正(马云,创始人,阿里巴巴) → 负(张勇,创始人,阿里巴巴)（张勇没创立阿里）
    # 为什么必须造假的？模型没见过"什么是不对"就学不会"什么是对"
    def negative(h, r, t):
        while True:  # 重采样直到换成真负样本（避免恰好替换出正样本）
            if rng.random() < 0.5:
                nh = rng.integers(0, len(ENTITIES))
                if (nh, r, t) not in triples:
                    return (nh, r, t)
            else:
                nt = rng.integers(0, len(ENTITIES))
                if (h, r, nt) not in triples:
                    return (h, r, nt)

    # 知识点 2.4：训练循环 —— margin loss + 随机梯度下降
    # loss = max(0, margin + d(正样本) - d(负样本))
    # 直觉：正样本分(距离)必须比负样本低至少 margin，否则计损失
    # 梯度用数值近似即可——演示代码不手推导数公式，np 对向量求导晦涩，
    # 采用"解析式一步到位"：d = sum|h+r-t|，其梯度符号由差值决定
    for epoch in range(epochs):
        total_loss = 0.0
        for h, r, t in triples:
            nh, _, nt = negative(h, r, t)  # 造负样本

            # 前向：算正负样本距离（分数）
            diff_pos = entity_vec[h] + rel_vec[r] - entity_vec[t]
            diff_neg = entity_vec[nh] + rel_vec[r] - entity_vec[nt]

            # L1 距离对每个分量的梯度 = sign(分量)（绝对值函数导数 = 符号）
            # 反向更新：loss 变大 = 正距离↑负距离↓；要降 loss 就反向移动
            d_pos = np.abs(diff_pos).sum()
            d_neg = np.abs(diff_neg).sum()
            if margin + d_pos - d_neg > 0:  # 未满足"拉开 margin"才有损失
                # 推正样本更近：向量沿 -sign(diff) 方向移动（公式推导结果）
                entity_vec[h] -= lr * np.sign(diff_pos)
                rel_vec[r] -= lr * np.sign(diff_pos)
                entity_vec[t] += lr * np.sign(diff_pos)
                # 推负样本更远：反向操作（h 越远离 t 组合，r 反向往回拉）
                entity_vec[nh] += lr * np.sign(diff_neg)
                rel_vec[r] -= lr * np.sign(diff_neg)
                entity_vec[nt] -= lr * np.sign(diff_neg)
                total_loss += margin + d_pos - d_neg

        # 每轮结束重新归一化实体向量（约束长度，训练稳定的关键）
        entity_vec /= np.linalg.norm(entity_vec, axis=1, keepdims=True)

        if epoch % 100 == 0 or epoch == epochs - 1:
            print(f"  epoch {epoch:4d}  loss={total_loss:.4f}")

    return entity_vec, rel_vec


def main():
    e_idx, r_idx = demo01_prepare()
    demo02_train(e_idx, r_idx)


if __name__ == "__main__":
    main()
