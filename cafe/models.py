"""对多组输入测试形状、运算性质、梯度、训练和因果性。"""

import math
from unittest.mock import patch
import torch
from torch import nn
from cafe.feedback import close, require, student, pair


def shape(value, expected, label):
    require(
        torch.is_tensor(value),
        f"{label} 需要张量，收到了 {type(value).__name__}。",
        "检查函数是否 return，以及是否意外转成了列表。",
    )
    require(
        tuple(value.shape) == expected,
        f"{label}的形状是 {tuple(value.shape)}，希望是 {expected}。",
        "给每条轴写上含义，核对第一个不同的维度。批量只有 1 时也要保留。",
    )


def near(value, ref, label, hint, atol=1e-5):
    shape(value, tuple(ref.shape), label)
    require(
        torch.allclose(value.detach().double(), ref.detach().double(), atol=atol, rtol=1e-5),
        f"{label}的数值不符。最大绝对差 {float((value.detach().double()-ref.detach().double()).abs().max()):.4g}。",
        hint,
    )


def grads(module):
    missing = [
        n
        for n, p in module.named_parameters()
        if p.grad is None or not torch.isfinite(p.grad).all()
    ]
    require(
        not missing,
        "参数缺少有限梯度  " + ", ".join(missing[:4]),
        "确认各层都参与输出，计算中途没有转成 Python 数字或切断梯度。",
    )


def check(key):
    if key == "16":
        f = student(key, "batch")
        for rows in [[[4, 7, 2], [3, 1, 9]], [[7]], [[3, 2], [9, 3], [5, 4]]]:
            x, last = pair(f(rows), "batch", "先检查 return。调用者要分别拿到整张表和最后一列。")
            shape(x, (len(rows), len(rows[0])), "整批订单")
            shape(last, (len(rows),), "最后一列")
            require(
                x.dtype == last.dtype == torch.long,
                "词编号应是 long 型。",
                "想想查表时索引为什么是整数。",
            )
            require(
                x.tolist() == rows and last.tolist() == [r[-1] for r in rows],
                "最后一列或行顺序不符。",
                "一行是一张订单。只选最后一行能得到每张订单的最后一个词吗？",
            )
    elif key == "17":
        f = student(key, "dot_scores")
        for leading in [(), (2,), (1,)]:
            a, b = torch.randn(*leading, 2, 4), torch.randn(*leading, 3, 4)
            result = f(a, b)
            ref = torch.einsum("...id,...jd->...ij", a, b)
            near(
                result, ref, "两条查询对三个候选", "共同的特征维度要相乘并求和。批量维不参与转置。"
            )
    elif key == "18":
        f = student(key, "features")
        for ids, size in [(torch.tensor([[0, 2], [1, 1]]), 5), (torch.tensor([[3, 1, 0]]), 4)]:
            x = f(ids, size)
            shape(x, (len(ids), ids.shape[1] * size), "每张订单的特征")
            require(x.dtype == torch.float32, "特征要送进浮点线性层。", "看独热编码的 dtype。")
            restored = x.reshape(len(ids), -1, size)
            require(
                ((restored == 0) | (restored == 1)).all()
                and (restored.sum(-1) == 1).all()
                and torch.equal(restored.argmax(-1), ids),
                "还原不了原来的词编号。",
                "逐词看每段有几个 1，检查展平时是否打乱了订单顺序。",
            )
    elif key == "19":
        f = student(key, "price_grad")
        with patch.object(
            torch.autograd, "backward", wraps=torch.autograd.backward
        ) as bwd, patch.object(torch.autograd, "grad", wraps=torch.autograd.grad) as grad:
            for args, want in [((2.0, 3, 9.0), -9.0), ((6.0, 2, 8.0), 8.0), ((3.0, 2, 6.0), 0.0)]:
                got = f(*args)
                close(
                    got,
                    want,
                    f"求梯度 {args}",
                    "损失里的二分之一有没有遗漏？梯度属于单价，不属于总价。",
                )
                moved = student("15", "price_step")(*args, 0.05)
                close(
                    (args[0] - moved) / 0.05,
                    got,
                    "手算更新与自动求导的方向",
                    "复查第 15 关，比较两边使用的损失约定。",
                )
            require(
                bwd.called or grad.called,
                "未观察到自动求导。",
                "这关用框架核对手工推导，试试对标量损失求导。",
            )
    elif key == "20":
        net = student(key, "DrinkNet")
        for b, i, h, o in [(5, 7, 9, 3), (1, 4, 6, 2)]:
            m = net(i, h, o)
            require(
                isinstance(m, nn.Module), "模型需要继承 nn.Module。", "检查类定义和父类初始化。"
            )
            layers = [
                (l.in_features, l.out_features) for l in m.modules() if isinstance(l, nn.Linear)
            ]
            require(
                sorted(layers) == sorted([(i, h), (h, o)]),
                "没有找到形状相接的两层 Linear。",
                "输入、隐藏层和输出的宽度由构造函数传入。各层要在初始化时注册。",
            )
            x = torch.randn(b, i)
            got = m(x)
            shape(got, (b, o), "预测分数")
            linear = [layer for layer in m.modules() if isinstance(layer, nn.Linear)]
            first = next(t for t in linear if t.in_features == i)
            second = next(t for t in linear if t.in_features == h)
            hidden = first(x).detach().clamp_min(0)
            near(
                got,
                second(hidden),
                "隐藏层激活后的原始分数",
                "检查非线性放在哪两层之间。输出端不要提前归一化。",
            )
            got.sum().backward()
            grads(m)
    elif key == "21":
        test_step()
    elif key in ("22", "27"):
        from cafe.experiment import experiment

        if key == "22":
            test_fit()
        else:
            test_prediction()
        _, hist, hits = experiment("mlp" if key == "22" else "lm")
        # 测实现与报告模型表现分开，准确率受初始化、机器与训练超参数影响。
        if hist[-1] >= hist[0] * 0.85 or hits["train"] < 42:
            print("实验提示  训练表现偏低。观察开头与末尾的损失，并检查每步更新及标签位置。")
        elif hits["valid"] < 18:
            print("实验提示  训练与验证有差距。对比同一对饮料的两张错单，保留验证集独立。")
        else:
            print("观察  只凭这 24 张新组合，无法判断模型能否处理没见过的饮料。")
    elif key == "23":
        test_mask()
    elif key == "24":
        test_attention()
    elif key == "25":
        test_block()
    elif key == "26":
        test_lm()
    else:
        raise ValueError("未知关卡")


def test_step():
    step = student("21", "train_step")
    for leading in [(3,), (2, 3)]:
        x = torch.randn(*leading, 4)
        y = torch.randint(0, 3, leading)
        model = nn.Linear(4, 3)
        opt = torch.optim.SGD(model.parameters(), lr=0.07)
        before = [p.detach().clone() for p in model.parameters()]
        loss = nn.CrossEntropyLoss()(model(x).flatten(0, -2), y.flatten())
        slopes = torch.autograd.grad(loss, list(model.parameters()))
        for p in model.parameters():
            p.grad = torch.full_like(p, 13.0)
        with patch.object(opt, "step", wraps=opt.step) as step_call:
            got = step(model, opt, x, y)
        require(
            step_call.call_count == 1,
            "优化器执行了 " + str(step_call.call_count) + " 次。",
            "求出梯度之后，谁负责改变参数？一次训练步只更新一次。",
        )
        close(got, loss.item(), "本次交叉熵", "返回更新前的 Python 数值。类别轴始终是最后一维。")
        for i, p in enumerate(model.parameters()):
            require(
                not torch.equal(p.detach(), before[i]),
                "训练前后参数完全相同。",
                "请检查反向传播和优化器使用的是不是同一个模型。",
            )
            near(
                (before[i] - p.detach()) / 0.07,
                slopes[i],
                "实际更新方向",
                "测试前故意留下了旧梯度。确认每一步清理了上次累计的值，损失取平均。",
            )


def test_fit():
    fit = student("22", "fit")
    net = nn.Linear(2, 2)
    x = torch.eye(2)
    y = torch.tensor([1, 0])
    opt = torch.optim.SGD(net.parameters(), lr=0.1)
    net.eval()
    with patch.object(opt, "step", wraps=opt.step) as advance:
        for n in [0, 3]:
            losses = fit(net, opt, x, y, n)
            require(
                isinstance(losses, list) and len(losses) == n and advance.call_count == n,
                f"要求 {n} 次更新，实际观察到 {advance.call_count} 次。",
                "检查循环次数、记录长度和 return 缩进。",
            )
        require(net.training, "模型还在评估模式。", "拟合前要明确切换模型状态。")
        require(
            all(type(t) in (int, float) for t in losses) and losses[0] > losses[-1],
            "简单的两样本试验没有按顺序记下下降的损失。",
            "先用 3 步检查每次拿到的值和保存顺序。",
        )


def test_mask():
    f = student("23", "weights")
    for b, t in [(2, 4), (1, 1), (1, 6)]:
        x = torch.randn(b, t, t) * 2 + 1000
        original = x.clone()
        w = f(x)
        shape(w, tuple(x.shape), "注意力权重")
        require(torch.equal(x, original), "原分数被覆盖了。", "换成非原地操作，保留输入用于比较。")
        require(
            torch.isfinite(w).all() and (w >= 0).all(),
            "出现非有限值或负权重。",
            "第一行至少要保留自己。试试框架的稳定 softmax。",
        )
        require(
            (w.triu(1) == 0).all(),
            "未来位置仍分到了权重。",
            "观察第 0 行第 1 列。把分数设为零会得到零概率吗？",
        )
        near(
            w.sum(-1),
            torch.ones(b, t),
            "每一行的概率总和",
            "检查 softmax 的维度，以及先遮挡还是先归一化。",
        )
        for i in range(t):
            near(
                w[:, i, : i + 1],
                original[:, i, : i + 1].softmax(-1),
                f"第 {i+1} 行可见部分",
                "对角线表示自己，也应该可见。",
            )
    x = torch.zeros(2, 2)
    near(
        f(x),
        torch.tensor([[1.0, 0.0], [0.5, 0.5]]),
        "两个词得分相同",
        "想象第一行能见到几列，第二行又能见到几列。",
    )


def test_attention():
    f = student("24", "attention")
    for d in (2, 5):
        q = torch.randn(2, 4, d, requires_grad=True)
        k = torch.randn(2, 4, d, requires_grad=True)
        v = torch.randn(2, 4, 3, requires_grad=True)
        context, w = pair(
            f(q, k, v), "attention", "第一个结果是混合后的上下文，第二个是用来检查的权重。"
        )
        shape(w, (2, 4, 4), "权重")
        shape(context, (2, 4, 3), "上下文")
        require((w.triu(1) == 0).all(), "注意力读取了未来。", "检查是否调用了第 23 关。")
        for i in range(4):
            score = (q[:, i : i + 1] * k[:, : i + 1]).sum(-1) / math.sqrt(d)
            near(
                w[:, i, : i + 1],
                score.softmax(-1),
                "缩放后的可见权重",
                "分母里的维度是每条键的特征数，不是词数。",
            )
        near(
            context,
            torch.einsum("bij,bjf->bif", w, v),
            "上下文",
            "被加权汇总的是值。键在前面用来计算相似度。",
        )
        context.square().sum().backward()
        require(
            all(a.grad is not None for a in (q, k, v)),
            "注意力没有完整的梯度路径。",
            "保持张量计算，不要把分数转成普通列表。",
        )


def test_block():
    net = student("25", "Block")(8)
    x = torch.randn(2, 5, 8, requires_grad=True)
    calls = {}

    def watch(name):
        def log(layer, args, out):
            calls[name] = (args[0], out)

        return log

    names = ["norm1", "query", "key", "value", "project", "norm2", "ff"]
    hooks = [getattr(net, n).register_forward_hook(watch(n)) for n in names]
    y = net(x)
    for h in hooks:
        h.remove()
    shape(y, tuple(x.shape), "块的输出")
    require(
        set(calls) == set(names),
        "没有经过这些模块  " + ", ".join(n for n in names if n not in calls),
        "沿着两条支路逐个核对模块名和调用顺序。",
    )
    near(calls["norm1"][0], x, "第一层归一化输入", "先看第一条支路从哪里开始。")
    for name in ["query", "key", "value"]:
        near(
            calls[name][0],
            calls["norm1"][1],
            name + " 的输入",
            "三个投影应当读到同一份已经归一化的特征。",
        )
    c, _ = student("24", "attention")(*(calls[n][1] for n in ["query", "key", "value"]))
    near(calls["project"][0], c, "输出投影的输入", "区分上下文和权重，检查 Q、K、V 的顺序。")
    near(
        calls["norm2"][0] - x,
        calls["project"][1],
        "第一条残差的增量",
        "主路需要保留哪一个未经归一化的输入？",
    )
    near(calls["ff"][0], calls["norm2"][1], "前馈层的输入", "检查第二次归一化的位置。")
    near(
        y - calls["norm2"][0],
        calls["ff"][1],
        "第二条残差的增量",
        "第二条支路的起点已经包含了注意力结果。",
    )
    y.square().mean().backward()
    grads(net)


def test_lm():
    net = student("26", "OrderLM")(13, 8, 6)
    ids = torch.tensor([[1, 3, 2, 6, 5], [1, 3, 2, 0, 9]])
    full = net(ids)
    shape(full, (2, 5, 13), "每个词的预测")
    near(full[0, :3], full[1, :3], "相同前缀的分数", "后两个词不同，但前面的预测不应该受影响。")
    prefix = net(ids[:1, :3])
    near(prefix, full[:1, :3], "单独输入前缀", "检查因果遮挡，以及位置编号是否从同样的地方开始。")
    near(
        net(ids.flip(0)),
        full.flip(0),
        "调换订单顺序",
        "位置沿时间轴编号，批量里的次序不该影响同一订单。",
    )
    full.square().sum().backward()
    grads(net)
    grad = net.position.weight.grad
    require(
        (grad[:5].abs().sum(-1) > 0).all() and (grad[5] == 0).all(),
        "位置表中参与更新的行不对。",
        "每张订单有 5 个词。应该查位置表的哪些行？",
    )


def test_prediction():
    f = student("27", "next_token")

    class Probe(nn.Module):
        def forward(self, x):
            self.seen = x.clone()
            return torch.nn.functional.one_hot((x + 2) % 7, 7).float() * 3

    for raw in [[[1, 3, 4], [3, 4, 6]], [[6, 0]]]:
        m = Probe()
        x = torch.tensor(raw)
        with torch.no_grad():
            guess = f(m, x)
        shape(guess, (len(raw),), "预测的词编号")
        require(
            hasattr(m, "seen") and torch.equal(m.seen, x) and guess.dtype == torch.long,
            "要让收到的模型读取整张订单并返回整数编号。",
            "真正作预测的是模型，结果不能直接从输入中抄出。",
        )
        require(
            guess.tolist() == [(row[-1] + 2) % 7 for row in raw],
            "选择的词编号不对。",
            "先固定时间位置，再沿词表轴找最大分数的位置。",
        )
