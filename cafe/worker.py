"""一次自测在一个新进程中运行，避免上次导入的文件或参数影响本次结果。"""

import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

from cafe.feedback import ROOT, Retry, METRICS

EXPLAIN = {
    "IndentationError": "同一段里的语句应左边对齐。冒号下面通常多缩进四个空格。",
    "TabError": "同一段里混用了 Tab 和空格。把缩进统一成空格。",
    "SyntaxError": "先看箭头附近和前一行。引号、括号要成对，代码里的括号和冒号用英文半角。",
    "NameError": "从下往上找这个名字第一次出现的位置。定义在使用前吗？大小写一致吗？",
    "UnboundLocalError": "进入不同分支时，这个变量每次都先得到了值吗？",
    "IndexError": "在出错行前打印列表和它的长度。两个元素只有下标 0 和 1，张量还要看是哪一维。",
    "KeyError": "检查词典中实际存在的键。字符串和同样外观的数字是两种键。",
    "ZeroDivisionError": "先检查分母。空列表时总数是几？",
    "AttributeError": "看报错里对象的类型。是不是把列表、函数、数字或 None 当成另一种对象了？",
    "TypeError": "先打印传入值的类型。函数是否交回了结果？参数数目和顺序匹配吗？",
    "ValueError": "检查实际的值、要解包的元素个数和形状。",
    "RuntimeError": "先打印每个张量的 shape 和 dtype。再检查需要求导的路径有没有被截断。",
    "ImportError": "看导入来自哪个文件，检查前置关卡的文件名和函数名。",
    "ModuleNotFoundError": "确认你在项目根目录运行，检查导入名。第 16 关有 PyTorch 的安装指引。",
    "EOFError": "自测没有键盘输入。只有第 03 关需要 input，其他关请用参数接收数据。",
    "RecursionError": "同一个函数是否一直在调用自己？先用很小的输入跟踪两步。",
    "FileNotFoundError": "确认文件名和文件夹没有改动，扩展名是 .py。",
}


def problem(error):
    if isinstance(error, Retry):
        return error.seen, error.hint
    kind = type(error).__name__
    line = ""
    if isinstance(error, SyntaxError):
        line = f'{Path(error.filename or "").name} 第 {error.lineno} 行，'
    else:
        frames = [
            frame
            for frame in traceback.extract_tb(error.__traceback__)
            if Path(frame.filename).parent == ROOT / "work"
        ]
        if frames:
            frame = frames[-1]
            line = f"{Path(frame.filename).name} 第 {frame.lineno} 行，"
    message = str(error).strip().split("\n")[0][:260]
    return f"{line}{kind} · {message}", EXPLAIN.get(
        kind, "从最小输入开始，打印出错前一步的值，再与题目约定对比。"
    )


def run(key):
    if key.startswith("g"):
        from cafe.git_checks import check
    elif int(key) <= 15:
        from cafe.basics import check
    else:
        if not importlib.util.find_spec("torch"):
            raise Retry(
                "当前 Python 环境里还没有 PyTorch。",
                "先按第 16 关创建环境并安装依赖。01–15 和 Git 关不需要 PyTorch。",
            )
        import torch

        torch.set_num_threads(1)
        torch.manual_seed(37)
        from cafe.models import check
    check(key)


if __name__ == "__main__":
    code, output = sys.argv[1:3]
    try:
        if code in ("play", "compare"):
            if not importlib.util.find_spec("torch"):
                raise Retry("这个 Python 尚未安装 PyTorch。", "先按第 16 关准备环境。")
            import torch

            torch.set_num_threads(1)
            from cafe.experiment import play, compare

            if code == "play":
                play(sys.argv[3:])
            else:
                compare()
        else:
            run(code)
        record = {"ok": True}
    except (Exception, SystemExit) as e:
        if os.environ.get("CAFE_DEBUG"):
            traceback.print_exc()
        seen, hint = problem(e)
        record = {"ok": False, "seen": seen, "hint": hint}
    if METRICS:
        record["metrics"] = METRICS
    Path(output).write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    sys.exit(0 if record["ok"] else 1)
