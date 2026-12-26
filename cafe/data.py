"""公开的数据说明见学习手册。这里没有下载、外部语料或随机拆分。"""

DRINKS = ("红茶", "牛奶", "果汁", "咖啡")
MODES = ("堂食", "打包", "外送")
TICKETS = ("一号", "二号")
WORDS = DRINKS + MODES + ("取",) + TICKETS
VOCAB = {word: i for i, word in enumerate(WORDS)}


def orders(part="all"):
    """同一对饮料留出一种用餐方式。两个取餐人一定落入同一个集合。"""
    if part not in ("all", "train", "valid"):
        raise ValueError(part)
    rows = []
    for i, a in enumerate(DRINKS):
        for j, b in enumerate(DRINKS):
            if i == j:
                continue
            for m, mode in enumerate(MODES):
                group = "valid" if m == (i + j) % len(MODES) else "train"
                if part in ("all", group):
                    for ticket, answer in zip(TICKETS, (a, b)):
                        rows.append([a, b, mode, "取", ticket, answer])
    return rows
