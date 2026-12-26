# 本关故意有一个错误。用 python go.py 10 复现，再读报错。
from work.s05 import pick
from work.s06 import parts


def serve(line):
    """输入一整行文本，返回应取的饮料名。"""
    drinks, ticket = parts(line.split())
    return pick(drinks[0], drinks[2], ticket)
