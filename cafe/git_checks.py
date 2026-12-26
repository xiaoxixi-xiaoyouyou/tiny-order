"""仅查询本地 Git。检查留下的文件、提交和分支关系，不监听操作或读 shell 历史。"""

import shutil
import subprocess

from cafe.feedback import ROOT, Retry, require


def git(*args, optional=False, cwd=ROOT):
    process = subprocess.run(
        ["git", "--no-pager", *args],
        cwd=cwd,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if process.returncode:
        if optional:
            return ""
        raise Retry(
            process.stderr.strip()[-230:] or "这个 Git 查询还没有结果。",
            "在项目根目录执行 git status，先确认当前仓库、分支和文件状态。",
        )
    return process.stdout.strip()


def in_history(commit):
    return commit and git("merge-base", commit, "HEAD", optional=True) == commit


def edited_on_both_sides(commit, path):
    parents = git("show", "-s", "--format=%P", commit).split()
    if len(parents) != 2:
        return False
    base = git("merge-base", *parents)
    states = [git("rev-parse", f"{rev}:{path}", optional=True) for rev in [base, *parents]]
    return all(states) and len(set(states)) == 3


def check(key):
    require(
        shutil.which("git"),
        "终端里找不到 Git。",
        "看手册的 Git 安装说明，重开终端后执行 git --version。",
    )
    top = git("rev-parse", "--show-toplevel", optional=True)
    require(
        top and ROOT.samefile(top),
        "当前项目还没有自己的 Git 仓库。",
        "确认终端位于 tiny-order 根目录，按 G1 初始化本地仓库。",
    )
    head = git("rev-parse", "--verify", "HEAD", optional=True)
    require(head, "当前分支还没有提交。", "先运行 git status，看看文件在工作区还是暂存区。")
    items = set(git("ls-tree", "-r", "--name-only", "HEAD").splitlines())
    require(
        "work/s01.py" in items
        and "journal.txt" in items
        and int(git("rev-list", "--count", "HEAD")) >= 2,
        "历史中需要项目快照和一份已提交的 journal.txt。",
        "用 git log --oneline 和 git status 分别检查历史与未提交文件。先完成 G1。",
    )
    if key == "g1":
        require(
            git("show", "HEAD:journal.txt").strip(),
            "学习记录仍为空。",
            "在 journal.txt 里写一句你对 add 和 commit 的理解并提交。",
        )
        print("当前提交 " + head[:8] + "，已找到第一关与学习记录。")
    elif key == "g2":
        merges = git("log", "--first-parent", "--merges", "--format=%H").split()
        evidence = any(git("diff", "--name-only", m + "^1", m, "--", "journal.txt") for m in merges)
        require(
            evidence,
            "主线上还没看到带回 journal.txt 改动的合并提交。",
            "看 git branch 和 git log --graph --oneline --all。确认实验分支真的提交过变动，合并时保留合并节点。",
        )
        require("work/s09.py" in items, "没有跟踪第 09 关。", "查看 git status，别漏掉自己的代码。")
        print("找到了把实验记录带回主线的合并节点。")
    elif key == "g3":
        url = git("remote", "get-url", "desk", optional=True)
        require(
            url.rstrip("/") in (".practice/desk.git", "./.practice/desk.git"),
            "还没看到练习用的本地远程 desk。",
            "运行 git remote -v。地址应指向当前目录内的 .practice/desk.git。",
        )
        friend = ROOT / ".practice" / "friend"
        require(
            (friend / ".git").is_dir(),
            "没有找到第二个工作目录。",
            "在根目录核对克隆位置 .practice/friend。",
        )
        commit = git("log", "-1", "--format=%H", "--", "team.txt", cwd=friend, optional=True)
        remote = git("rev-parse", "--verify", "refs/remotes/desk/main", optional=True)
        require(
            commit
            and remote
            and in_history(commit)
            and git("merge-base", commit, remote, optional=True) == commit
            and "小林" in git("show", commit + ":team.txt", optional=True),
            "同伴关于小林的提交还没有同时进入 desk/main 和当前历史。",
            "区分同伴提交、推送、主目录抓取、主目录合并四步。用 git log --all --graph --oneline 比较指针。",
        )
        print("同伴的提交 " + commit[:8] + " 已进入当前历史。")
    elif key == "g4":
        require(
            not git("ls-files", "-u"),
            "Git 仍有未解决的冲突。",
            "核对 team.txt 和 git status。编辑后需要暂存解决结果并完成合并。",
        )
        text = git("show", "HEAD:team.txt")
        require(
            all(name in text for name in ["小林", "小周"])
            and all(mark not in text for mark in ["<<<<<<<", "=======", ">>>>>>>"]),
            "最终值班表要同时保留小林和小周，没有冲突标记。",
            "确认合并结果已经提交，查看 git show HEAD:team.txt。",
        )
        merges = git("log", "--first-parent", "--merges", "--format=%H").split()
        require(
            any(edited_on_both_sides(m, "team.txt") for m in merges),
            "未发现两边各自修改 team.txt 的合并历史。",
            "从共同的起点开分支，两边各改同一行并提交，再回主线合并。",
        )
        print("两个分支都改过值班表，合并结果保留了两个人。")
    elif key == "g5":
        require(
            git("branch", "--show-current") == "main",
            "当前分支不是 main。",
            "查看 git branch，确认你准备发布哪个版本。",
        )
        require(
            not git("status", "--porcelain", "--untracked-files=normal"),
            "还有尚未保存到历史的工作区改动。",
            "看 git status，按文件检查差异。只提交你打算保留的文件。",
        )
        require(
            all(f"work/s{i:02}.py" in items for i in range(1, 28)),
            "有练习文件没有纳入版本。",
            "查看 git ls-files work。",
        )
        edits = git("log", "--format=%H", "--", "oops.txt").split()
        require(
            len(edits) >= 2
            and "oops.txt" not in items
            and git("show", edits[1] + ":oops.txt", optional=True),
            "应能看到临时文件被加入又撤销的历史。",
            "先确认练习提交只涉及 oops.txt。用 git log --oneline -- oops.txt 对照。",
        )
        release = git("rev-parse", "--verify", "refs/tags/v1.0^{commit}", optional=True)
        require(
            in_history(release) and git("merge-base", release, edits[0], optional=True) == edits[0],
            "尚未找到撤销之后发布的 v1.0 标签。",
            "查看 git tag 和 git log --oneline --decorate，已占用的标签不要强行覆盖。",
        )
        print(f"版本 v1.0 对应 {release[:8]}，工作区干净。")
