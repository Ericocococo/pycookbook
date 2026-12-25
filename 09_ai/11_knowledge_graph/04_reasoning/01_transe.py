"""TransE —— 用向量算术做知识推理

Python 3.12 | 依赖：numpy | 运行：python 01_transe.py
演示：纯 numpy 实现 TransE，训练后用向量推理补全缺失的三元组
术语：TransE=Translating Embedding，平移嵌入模型，核心假设 h + r ≈ t；
      Embedding=嵌入，把符号(实体/关系)映射成稠密向量的过程；
      Margin Loss=边际损失，让正负样本分数拉开一个边距的损失函数

阶段模块（均可单独运行）：
    graph_data.py    ① 数据准备（实体 / 关系 / 已知三元组）
    transe_train.py  ② 训练（SGD + 负采样 + margin loss）
    transe_predict.py ③ 推理（链接预测 + 逆向补头）
"""

from graph_data import demo01_prepare
from transe_predict import demo03_predict
from transe_train import demo02_train


def main():
    e_idx, r_idx = demo01_prepare()
    e_vec, r_vec = demo02_train(e_idx, r_idx)
    demo03_predict(e_vec, r_vec, e_idx, r_idx)


if __name__ == "__main__":
    main()
