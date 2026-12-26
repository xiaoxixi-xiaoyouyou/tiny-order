"""前十五关只依赖 Python 标准库。测试用新的输入再次调用学生自己的函数。"""

import ast
import io
import random
import runpy
from contextlib import redirect_stdout
from unittest.mock import patch

from cafe.data import orders
from cafe.feedback import ROOT, Retry, close, require, same, student


def run_script(stage, person=None, numbers=None):
    path = ROOT / "work" / f"s{stage}.py"
    out = io.StringIO()
    with redirect_stdout(out), patch("builtins.input", return_value=person or "") as read:
        if numbers is None:
            runpy.run_path(str(path), run_name="__main__")
        else:
            # 只在内存里替换题给的三个数，绝不改动原文件。
            tree = ast.parse(path.read_text(encoding="utf-8"), str(path))
            found = set()
            for node in tree.body:
                if isinstance(node, ast.Assign) and len(node.targets) == 1:
                    key = getattr(node.targets[0], "id", None)
                    if key in numbers and key not in found:
                        node.value = ast.copy_location(ast.Constant(numbers[key]), node.value)
                        found.add(key)
            require(
                found == set(numbers),
                "题目提供的变量不全。",
                "保留 unit、cups 和 paid 三行，只改找零的表达式。",
            )
            ns = {}
            exec(compile(tree, str(path), "exec"), ns)
            return ns.get("change")
        if person is not None:
            require(read.called, "还没有读入客人名字。", "让程序在运行时问客人名字，保留 input。")
    return out.getvalue().strip()


def check(key):
    if key == "01":
        same(
            run_script(key),
            "小店开张",
            "屏幕上的字",
            "看一眼引号里面，标点、多余的空格和漏掉的字也会改变结果。按保存再试。",
        )
    elif key == "02":
        for u, c, paid, expected in [
            (6, 3, 20, 2),
            (4, 5, 20, 0),
            (9, 2, 50, 32),
            (2.5, 3, 10, 2.5),
        ]:
            got = run_script(key, numbers=dict(unit=u, cups=c, paid=paid))
            close(
                got,
                expected,
                f"单价 {u}，{c} 杯，交了 {paid} 元",
                "先在纸上分别算总价和找零。看看三个变量是不是都用到了。",
            )
    elif key == "03":
        for person in ["小林", "Alex", "阿青"]:
            same(
                run_script(key, person),
                "你好，" + person,
                f"输入 {person}",
                "检查中文逗号、空格和客人的名字。输入提示不参与比较。",
            )
    elif key == "04":
        f = student(key, "total")
        for u, n, want in [(3, 4, 12), (2.5, 5, 12.5), (9, 0, 0), (4, 7, 28)]:
            close(
                f(u, n),
                want,
                f"total({u}, {n})",
                "函数调用者需要拿回一个数。打印和返回有什么区别？",
            )
    elif key == "05":
        f = student(key, "pick")
        for a, b, t, y in [
            ("茶", "奶", "二号", "奶"),
            ("水", "汁", "一号", "水"),
            ("水", "汁", "二号", "汁"),
            ("咖啡", "茶", "一号", "咖啡"),
        ]:
            same(
                f(a, b, t),
                y,
                f"两杯是 {a} 和 {b}，取 {t}",
                "把同一对饮料分别用两个号牌走一遍。两个分支都能走到吗？",
            )
    elif key == "06":
        f = student(key, "parts")
        for a, b, t in [("奶", "茶", "二号"), ("水", "汁", "一号")]:
            row = [a, b, "打包", "取", t]
            same(
                f(row[:]),
                ([a, b], t),
                f"拆开 {row}",
                "要交回两个值。第一项是列表，第二项是一个字符串。切片右边界包含在结果里吗？",
            )
    elif key == "07":
        f = student(key, "accuracy")
        for a, b, y in [
            (["红", "红", "绿"], ["红", "绿", "绿"], 2 / 3),
            ([3], [2], 0),
            ([4, 5], [4, 5], 1),
            ([], [], 0),
            ([1, 1, 2], [2, 2, 2], 1 / 3),
        ]:
            close(
                f(a, b), y, f"{a} 对照 {b}", "逐个位置比较。总共有几次比较？空列表时还能做除法吗？"
            )
    elif key == "08":
        f = student(key, "first_drinks")
        rows = [
            ["茶", "奶", "打包", "取", "二号"],
            ["奶", "茶", "外送", "取", "二号"],
            ["茶", "汁", "堂食", "取", "一号"],
        ]
        for data, y in [(rows, ["茶", "奶", "茶"]), ([], []), (rows[1:], ["奶", "茶"])]:
            same(
                f([r[:] for r in data]),
                y,
                f"共 {len(data)} 张订单",
                "每轮只添加一个词。看看返回语句在循环内还是循环外。",
            )
    elif key == "09":
        f = student(key, "encode")
        for voc, result in [({"灯": 4, "门": 1}, [1, 4, 1]), ({"灯": 0, "门": 6}, [6, 0, 6])]:
            same(
                f(["门", "灯", "门"], voc.copy()),
                result,
                f"词典换成 {voc}",
                "同一个词在不同词典里编号可能不同。每次查的是传入的词典吗？",
            )
        same(f([], {}), [], "没有词", "想想零次循环后还剩下什么。")
    elif key == "10":
        f = student(key, "serve")
        for line, result in [
            ("红茶 牛奶 堂食 取 二号", "牛奶"),
            ("水   茶  打包 取 一号", "水"),
            ("豆浆 米汤 外送 取 二号", "米汤"),
        ]:
            same(f(line), result, line, "先检查 parts 拆出来的列表，再看给 pick 的三个值。")
    elif key == "11":
        counter = student(key, "Counter")
        a, b = counter(2), counter(0)
        for obj, inc, new in [(a, 3, 5), (a, 1, 6), (b, 4, 4), (a, 0, 6)]:
            same(
                obj.add(inc),
                new,
                f"柜台增加 {inc} 杯",
                "每个对象需要独立保存累计值。再调用一次会怎样？",
            )
            same(
                getattr(obj, "count", None), new, "查柜台的 count", "保存到对象上，下一次才能访问。"
            )
    elif key == "12":
        f = student(key, "repeat")
        calls = []

        def grow(z):
            calls.append(z)
            return 2 * z + 1

        same(
            f(grow, 1, 3),
            15,
            "从 1 开始，每次翻倍再加 1，执行三次",
            "每一轮的输入来自上一轮的返回值。",
        )
        same(calls, [1, 3, 7], "传给动作的输入记录", "检查调用次数和调用顺序。")
        same(f(abs, -4, 0), -4, "零次动作", "完全不执行时该保留哪个值？")
        same(f(str.upper, "tea", 1), "TEA", "把动作换成字符串大写", "不要假设 step 只处理数字。")
    elif key == "13":
        import work.s07 as scoring
        import work.s10 as counter

        with patch.object(counter, "serve", wraps=counter.serve) as route, patch.object(
            scoring, "accuracy", wraps=scoring.accuracy
        ) as score:
            f = student(key, "evaluate")
            first = f(["水 茶 外送 取 一号", "奶 汁 打包 取 二号"], ["水", "茶"])
            close(first, 0.5, "两张订单里有一张错标", "检查输入顺序，使用传入的标签打分。")
            require(
                route.call_count >= 2 and score.called,
                "没有同时观察到第 10 关和第 07 关的函数调用。",
                "本关要组合已有模块。从 work 导入并使用已有的接单和计分函数。",
            )
        data = orders()
        random.Random(231).shuffle(data)
        lines = [" ".join(r[:-1]) for r in data]
        answers = [r[-1] for r in data]
        close(
            f(lines[:], answers[:]), 1, "72 张真实标签", "单独复测 07 和 10，再检查有没有逐行调用。"
        )
        changed = answers[:]
        changed[::3] = ["故意错标"] * 24
        close(
            f(lines, changed),
            2 / 3,
            "人为错标 24 张",
            "评测时只能对照实际收到的标签，不能假定标签总是正确。",
        )
        close(f([], []), 0, "没有订单", "空列表也要交给计分函数。")
        print("72 张单中，规则店员答对 72 张。始终猜红茶只能答对 18 张。")
    elif key == "14":
        f = student(key, "shift")
        for seq, want in [
            ([9, 7, 3, 6], ([9, 7, 3], [7, 3, 6])),
            ([5, 0], ([5], [0])),
            ([4], ([], [])),
        ]:
            same(
                f(seq[:]),
                want,
                f"完整序列 {seq}",
                "画两排等长的小格。上下相对的两个词在原句中隔几步？",
            )
    elif key == "15":
        step = student(key, "price_step")
        for args, want in [
            ((2.0, 3.0, 9.0, 0.1), 2.9),
            ((5.0, 2.0, 6.0, 0.05), 4.6),
            ((4.0, 2.0, 8.0, 0.2), 4.0),
            ((4.0, 1.0, 2.0, 0.0), 4.0),
        ]:
            close(
                step(*args),
                want,
                f"单价、杯数、总价、学习率 = {args}",
                "想一想误差的正负、杯数的倍数和步长。学习率为零时应怎样？",
            )
        repeat = student("12", "repeat")
        final = repeat(lambda w: step(w, 2, 7, 0.1), 0.0, 20)
        close(
            final,
            3.5,
            "20 次更新，两杯实收 7 元",
            "先看第 1 次和第 2 次是否更接近，再检查第 12 关。",
            0.001,
        )
        print(f"从 0 元起步，20 次后每杯约 {final:.4f} 元。把学习率调大，单价还会靠近吗？")
    else:
        raise Retry("未知练习编号。", "运行 python go.py 查看路线。")
