from torch.nn import functional as F


def features(ids, size):
    """把 [B,T] 的编号变成 [B,T*size] 的浮点特征。每个词用独热向量表示。"""
    pass
