import torch
from torch import nn
from work.s25 import Block


class OrderLM(nn.Module):
    """词向量、位置向量、两个单头块、输出层。只在 CPU 上运行。"""

    def __init__(self, size, width, limit):
        super().__init__()
        self.token = nn.Embedding(size, width)
        self.position = nn.Embedding(limit, width)
        self.blocks = nn.Sequential(Block(width), Block(width))
        self.norm = nn.LayerNorm(width)
        self.head = nn.Linear(width, size)

    def forward(self, ids):
        """传入词编号 [B,T]，为每个位置输出下一词的原始分数 [B,T,V]。"""
        pass
