"""自测只报告反例与思考方向，不改学生文件。"""

import importlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Retry(Exception):
    def __init__(self, seen, hint):
        self.seen = seen
        self.hint = hint
        super().__init__(seen)


def require(ok, seen, hint):
    if not ok:
        raise Retry(seen, hint)


def short(obj):
    text = f"{obj:.7g}" if isinstance(obj, float) else repr(obj)
    return text if len(text) <= 110 else text[:105] + " …"


def same(got, want, case, hint):
    ok = got == want
    if got is None and want is not None:
        hint = "函数交回了 None。是不是只打印了结果，或还有一条分支没有 return？"
    require(ok, f"{case} → 得到 {short(got)}，应该得到 {short(want)}。", hint)


def pair(result, label, hint):
    require(
        isinstance(result, (list, tuple)) and len(result) == 2,
        f"{label} 要交回两个结果，实际收到 {short(result)}。",
        hint,
    )
    return result


def close(got, want, case, hint, tol=1e-5):
    ok = isinstance(got, (int, float)) and not isinstance(got, bool)
    require(
        ok and math.isclose(got, want, rel_tol=tol, abs_tol=tol),
        f"{case} → 得到 {short(got)}，目标约为 {want:.6g}。",
        hint,
    )


def student(stage, name):
    mod = importlib.import_module(f"work.s{stage}")
    require(
        hasattr(mod, name),
        f"在 work/s{stage}.py 中没有找到 {name}。",
        "逐字核对名字、大小写和缩进，确认定义放在文件最外层，并已保存。",
    )
    fn = getattr(mod, name)
    require(callable(fn), f"{name} 现在不能被调用。", "检查是否把函数名重新赋给了一个数或列表。")
    return fn


# 只供本次子进程记录可视化用的测量值。
METRICS = {}
