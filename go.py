"""学生入口。运行 python go.py 查看下一步。"""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from cafe.catalog import ROUTE, TITLES, USES, WHY, REFLECT
from cafe.feedback import ROOT

STATE = ROOT / ".local" / "progress.json"
GUIDE = ROOT / "开始学习.html"
CLI = "python go.py" if os.name == "nt" else "python3 go.py"


def fingerprint(key):
    digest = hashlib.sha256()

    def collect(k):
        if k.startswith("g"):
            # 历史练习只代表上次检查结果，最终验收时会重新核对仓库。
            digest.update(k.encode())
            return
        path = ROOT / "work" / ("s" + k + ".py")
        digest.update(path.read_bytes() if path.is_file() else b"(missing)")
        for dep in USES.get(k, ()):
            collect(dep)

    collect(key)
    return digest.hexdigest()


def load_progress():
    try:
        result = json.loads(STATE.read_text(encoding="utf-8"))
        if isinstance(result, dict):
            return {k: v for k, v in result.items() if k in TITLES and isinstance(v, dict)}
    except (ValueError, OSError):
        pass
    return {}


def current(records):
    return {k: dict(v, stale=v.get("hash") != fingerprint(k)) for k, v in records.items()}


def write_progress(records):
    STATE.parent.mkdir(exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STATE)
    if GUIDE.is_file():
        # HTML 中只写安全序列化后的文本，不把学生输出解释成代码。
        data = json.dumps(current(records), ensure_ascii=True).replace("<", r"\u003c")
        html = GUIDE.read_text(encoding="utf-8").replace("/*PROGRESS*/{}", data)
        (ROOT / "我的进度.html").write_text(html, encoding="utf-8")


def status(records):
    records = current(records)
    todo = []
    for k in ROUTE:
        entry = records.get(k, {})
        flag = (
            "待复测"
            if entry.get("stale")
            else "通过" if entry.get("ok") else "再试" if entry else "未做"
        )
        print(f"  {k:>2}  {flag:<3}  {TITLES[k]}")
        if flag != "通过":
            todo.append(k)
    print(f"\n通过 {len(ROUTE)-len(todo)}/{len(ROUTE)} · Git 关显示上次自测结果。")
    if todo:
        print(f"下一步  打开 开始学习.html 找到 {todo[0]}，练完运行 {CLI} {todo[0]}")
    else:
        print(f"可以运行 {CLI} all 重新验收，再换一张订单考考模型。")


def invoke(code, extra=()):
    limit = 12 if code.startswith("g") or code.isdigit() and int(code) <= 15 else 90
    env = dict(
        os.environ,
        PYTHONUTF8="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        GIT_TERMINAL_PROMPT="0",
    )
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "result.json"
        args = [sys.executable, "-B", "-m", "cafe.worker", code, str(out), *extra]
        try:
            proc = subprocess.run(
                args,
                cwd=ROOT,
                env=env,
                stdin=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
                timeout=limit,
            )
        except subprocess.TimeoutExpired:
            return dict(
                ok=False,
                seen=f"运行超过 {limit} 秒，已停止本次检查。",
                hint="检查循环的停止条件。第一次加载 PyTorch 较慢时可以再次尝试。",
            )
        if env.get("CAFE_DEBUG") and proc.stderr:
            print(proc.stderr[-2500:])
        if not out.exists():
            return dict(
                ok=False,
                seen=f"自测进程提前结束，退出码 {proc.returncode}。" + proc.stderr[-260:],
                hint="先检查 Python 环境和终端最后一条错误。",
            )
        result = json.loads(out.read_text(encoding="utf-8"))
        result["log"] = proc.stdout.strip()[-1200:]
        return result


def test(key, records):
    print(f"\n{key} · {TITLES[key]}", flush=True)
    before = fingerprint(key)
    result = invoke(key)
    records[key] = dict(result, hash=before, tries=records.get(key, {}).get("tries", 0) + 1)
    if result.get("log"):
        print(result["log"])
    if result["ok"]:
        print("通过  " + WHY[key])
        if key in REFLECT:
            print("想一想  " + REFLECT[key])
    else:
        deps = [
            k
            for k in USES.get(key, [])
            if not records.get(k, {}).get("ok") or records[k].get("hash") != fingerprint(k)
        ]
        if deps:
            print("这个任务会调用此前的代码。建议先复测 " + "、".join(deps) + "。")
            records[key]["deps"] = deps
        print("还差一步  " + result["seen"])
        print("试一试  " + result["hint"])
        print(f"再测一次  {CLI} {key}")
    return result["ok"]


def main(args):
    records = load_progress()
    arg = args[0].lower() if args else "status"
    if arg.isdecimal():
        arg = arg.zfill(2)
    if arg in ("status", "-h", "--help", "help"):
        print("两杯之间 · 自己写一位会接单的小店员\n")
        print(f"第一次来？双击「开始学习.html」。看一张订单可运行 {CLI} demo。")
        print(f"单关  {CLI} 1     全部  {CLI} all     最终试单  {CLI} play")
        if records:
            write_progress(records)
        status(records)
        return 0
    if arg == "demo":
        print(
            "一号点红茶，二号点牛奶。\n红茶 牛奶 堂食 取 二号 → 牛奶\n只把“二号”改成“一号”，会发生什么？"
        )
        print("这是示例订单。先打开 work/s01.py，学会修改自己的第一行。")
        return 0
    if arg in ("play", "compare"):
        result = invoke(arg, args[1:])
        print(result.get("log", ""))
        if not result["ok"]:
            print(result["seen"], result["hint"], "先完成第 27 关。")
        return int(not result["ok"])
    if arg == "all":
        failed = []
        for key in ROUTE:
            if not test(key, records):
                failed.append(key)
        write_progress(records)
        print(
            f"\n本次通过 {len(ROUTE)-len(failed)}/{len(ROUTE)}。"
            + (" 优先复查 " + "、".join(failed) if failed else " 全套复测通过。")
        )
        return int(bool(failed))
    if arg not in TITLES:
        print(f"没有这个关卡。试试 {CLI} 1、{CLI} g1 或 {CLI}。")
        return 2
    ok = test(arg, records)
    write_progress(records)
    if ok and arg != ROUTE[-1]:
        following = ROUTE[ROUTE.index(arg) + 1]
        print(f"下一关  {following} · {TITLES[following]}")
    if ok and arg == ROUTE[-1]:
        print(f"最后，运行 {CLI} all 重新验证整个项目。")
    print("记录已保存在本机。打开或刷新「我的进度.html」查看。")
    return int(not ok)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        print("\n本次自测已停止。")
        sys.exit(130)
