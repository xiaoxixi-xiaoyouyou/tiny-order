from torch import nn


class DrinkNet(nn.Module):
    def __init__(self, width, hidden, classes):
        super().__init__()
        # 在这里定义两层 Linear 和一个 ReLU，分别保存到 self 上。

    def forward(self, x):
        """输入 [B,width]，输出 [B,classes] 原始分数。"""
        pass
