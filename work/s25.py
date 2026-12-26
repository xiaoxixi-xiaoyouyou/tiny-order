from torch import nn
from work.s24 import attention


class Block(nn.Module):
    """一个单头、前置归一化的 Transformer 块。层已经装好，请决定数据如何流过它们。"""

    def __init__(self, width):
        super().__init__()
        self.norm1 = nn.LayerNorm(width)
        self.query = nn.Linear(width, width)
        self.key = nn.Linear(width, width)
        self.value = nn.Linear(width, width)
        self.project = nn.Linear(width, width)
        self.norm2 = nn.LayerNorm(width)
        self.ff = nn.Sequential(
            nn.Linear(width, 2 * width),
            nn.ReLU(),
            nn.Linear(2 * width, width),
        )

    def forward(self, x):
        """[B,T,D] 进，[B,T,D] 出。两条支路各有一次残差相加。"""
        pass
