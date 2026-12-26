from torch.nn import functional as F


def train_step(model, optimizer, x, y):
    """执行一次参数更新，返回本步更新前的交叉熵数值。

    模型输出最后一维是类别数，前面可能有一维或两维。
    y 和输出的前几维一一对应。
    """
    pass
