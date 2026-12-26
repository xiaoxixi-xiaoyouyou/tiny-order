"""固定的 CPU 实验。数据和评分方式公开，真正的预测、训练、计分交给 work/。"""

import math
import torch
from cafe.data import DRINKS, MODES, TICKETS, WORDS, VOCAB, orders
from cafe.feedback import METRICS, require, student, close

SEED = 37
CONFIG = {
    "mlp": dict(width=48, steps=80, lr=0.025),
    "lm": dict(width=32, steps=240, lr=0.004),
}


def examples(part, task):
    rows = orders(part)
    encode, shift, batch = student("09", "encode"), student("14", "shift"), student("16", "batch")
    pairs = [shift(encode(row, VOCAB)) for row in rows]
    x, _ = batch([p[0] for p in pairs])
    y, last = batch([p[1] for p in pairs])
    require(
        x.shape == y.shape == (len(rows), 5),
        "订单和标签的形状不符合预期。",
        "复测第 09、14、16 关。",
    )
    require(
        all(
            [WORDS[i] for i in xs] == row[:-1] and [WORDS[j] for j in ys] == row[1:]
            for row, xs, ys in zip(rows, x.tolist(), y.tolist())
        ),
        "编号还原出的词与原订单不一致。",
        "确认没有把答案放入模型输入，标签相对输入要向前错开一位。",
    )
    if task == "mlp":
        return student("18", "features")(x, len(WORDS)), last
    return x, y


def experiment(task, seed=SEED, display=True):
    torch.manual_seed(seed)
    args = CONFIG[task]
    is_mlp = task == "mlp"
    x, y = examples("train", task)
    size = len(WORDS)
    if is_mlp:
        model = student("20", "DrinkNet")(x.shape[1], args["width"], size)
    else:
        model = student("26", "OrderLM")(size, args["width"], x.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=args["lr"])
    fit = student("22", "fit")
    history = fit(model, opt, x, y, args["steps"])
    require(
        isinstance(history, list) and len(history) == args["steps"],
        "训练记录不完整。",
        "每更新一次就记下这次的损失，检查返回的位置。",
    )
    require(
        all(type(v) in (int, float) and math.isfinite(v) for v in history),
        "损失不是有限数值。",
        "检查学习率、掩码，以及存入列表的是数值还是张量。",
    )
    model.eval()
    results = {}
    with torch.no_grad():
        for part in ("train", "valid"):
            inputs, targets = examples(part, task)
            if is_mlp:
                pred = model(inputs).argmax(-1)
            else:
                pred = student("27", "next_token")(model, inputs)
                targets = targets[:, -1]
            require(
                pred.shape == targets.shape,
                "预测和目标的个数不同。",
                "每张订单只计算最后一次取杯的命中情况。",
            )
            measured = student("07", "accuracy")(pred.tolist(), targets.tolist())
            matches = (pred == targets).sum().item()
            close(
                measured,
                matches / len(targets),
                "第 07 关与实际命中数对照",
                "重新检查 accuracy 处理编号的方式。",
            )
            results[part] = matches
            if part == "valid":
                misses = [
                    f'{" ".join(row[:-1])} → 预测 {WORDS[p]}，实际 {row[-1]}'
                    for row, p, t in zip(orders(part), pred.tolist(), targets.tolist())
                    if p != t
                ]
    METRICS.update(
        task=task,
        loss=[round(float(n), 6) for n in history],
        seed=seed,
        train=results["train"],
        valid=results["valid"],
        misses=misses[:3],
    )
    if display:
        print(
            f'CPU · seed {seed} · {args["steps"]} 次更新 · {sum(p.numel() for p in model.parameters())} 个参数'
        )
        print(
            f'交叉熵  {history[0]:.4f} → {history[-1]:.4f}（{ "只算取杯" if is_mlp else "五个位置的平均值" }）'
        )
        print(f'取杯正确  训练 {results["train"]}/48 · 验证 {results["valid"]}/24 · 总猜红茶 6/24')
        if misses:
            print("一张错单  " + misses[0])
    return model, history, results


def play(args):
    if not args:
        args = ["红茶", "牛奶", "堂食", "二号"]
    require(
        len(args) == 4
        and args[0] in DRINKS
        and args[1] in DRINKS
        and args[0] != args[1]
        and args[2] in MODES
        and args[3] in TICKETS,
        "需要两种不同的饮料、一种方式和一个号牌。",
        f"饮料选自 {DRINKS}，方式选自 {MODES}，号牌选自 {TICKETS}。",
    )
    model, _, _ = experiment("lm", display=False)
    print("刚用 48 张训练订单重新训练。只换号牌，再试两次。")
    captured = {}

    def save(name):
        def hook(module, inputs, output):
            captured[name] = output

        return hook

    for name in ("query", "key", "value"):
        getattr(model.blocks[-1], name).register_forward_hook(save(name))
    line = [*args[:3], "取", args[3]]
    other = line[:4] + [t for t in TICKETS if t != args[3]]
    with torch.no_grad():
        encode = student("09", "encode")
        ids, _ = student("16", "batch")([encode(row, VOCAB) for row in (line, other)])
        pred = student("27", "next_token")(model, ids)
        logits = model(ids)
        probs = logits[:, -1, :].softmax(dim=-1)
        _, attn = student("24", "attention")(*(captured[n] for n in ("query", "key", "value")))
    for i, row in enumerate([line, other]):
        print(f'{" ".join(row)} → {WORDS[pred[i]]}（模型分配的概率 {probs[i,pred[i]].item():.1%}）')
        print(
            "末层最后一行  " + "  ".join(f"{w} {v:.0%}" for w, v in zip(row, attn[i, -1].tolist()))
        )
    print("这些权重描述本层怎样混合信息，不能单凭权重断定预测的原因。")


def compare():
    print("只更换初始化种子，数据和训练设置固定。以下两次用于观察差异，不代表平均成绩。")
    for seed in [SEED, 513]:
        experiment("lm", seed=seed)
    print("想一想：两次训练的损失变化和取杯命中数是否总是同步？")
