"""Synthetic two-branch regression. Requires Python 3.8+ and Git 2.32+.

All Git commands run in one new disposable repository next to this file.
No remote, network, dependency installation or real project is needed.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile


BASE_BOARD = """def visible(rows):
    return sorted((r for r in rows if not r.archived), key=lambda r: r.created)
"""
BASE_DISPATCH = """def next_task(rows):
    return min(rows, key=lambda r: r.created)
"""
BOARD_A = """def visible(rows):
    return sorted((r for r in rows if not r.archived),
                  key=lambda r: (-r.priority, r.created))
"""
DISPATCH_B = """from board import visible

def next_task(rows):
    return visible(rows)[0]
"""
FIXED_BOARD = """def active(rows):
    return [r for r in rows if not r.archived]

def visible(rows):
    return sorted(active(rows), key=lambda r: (-r.priority, r.created))
"""
FIXED_DISPATCH = """from board import active

def next_task(rows):
    return min(active(rows), key=lambda r: r.created)
"""
CHECKS = """import sys
from collections import namedtuple
from board import visible
from dispatch import next_task

Task = namedtuple('Task', 'id created priority archived')
t0 = Task('T00', '08:50', 1, True)
t1 = Task('T01', '09:00', 1, False)
t2 = Task('T02', '09:05', 9, False)
checks = {
    'oldest': ('T01', lambda: next_task([t1, t2]).id),
    'priority': ('T02', lambda: visible([t1, t2])[0].id),
    'archive': ('T01', lambda: next_task([t0, t1]).id),
}
passed = True
for name in sys.argv[1:]:
    want, action = checks[name]
    got = action()
    print(name, 'expected=' + want, 'actual=' + got, 'PASS' if got == want else 'FAIL')
    passed = passed and got == want
sys.exit(0 if passed else 1)
"""


def demo(repo):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME="Demo", GIT_AUTHOR_EMAIL="demo@example.invalid",
               GIT_COMMITTER_NAME="Demo", GIT_COMMITTER_EMAIL="demo@example.invalid")

    def git(*args):
        return subprocess.run(["git", *args], cwd=repo, env=env, check=True,
                              stdout=subprocess.PIPE, text=True).stdout.strip()

    def commit(label, **files):
        for name, source in files.items():
            (repo / (name + ".py")).write_bytes(source.encode("ascii"))
        git("add", "--", "*.py")
        git("commit", "-qm", label)
        return git("rev-parse", "HEAD")

    def verify(label, names, expected_code=0):
        print(label, git("rev-parse", "HEAD"))
        result = subprocess.run([sys.executable, "-E", "-B", "-S", "check.py", *names],
                                cwd=repo, env=env, stdout=subprocess.PIPE, text=True)
        print(result.stdout, end="")
        print("test_exit=" + str(result.returncode))
        if result.returncode != expected_code or len(result.stdout.splitlines()) != len(names):
            raise RuntimeError("Unexpected test result at " + label)
        if expected_code and result.stdout.splitlines() != [
            "oldest expected=T01 actual=T02 FAIL",
            "priority expected=T02 actual=T02 PASS",
            "archive expected=T01 actual=T01 PASS",
        ]:
            raise RuntimeError("Failure does not match the intended regression")

    print("Python", sys.version.split()[0], "/", git("--version"))
    git("init", "-q", "--template=", "-b", "main")
    base = commit("baseline", board=BASE_BOARD, dispatch=BASE_DISPATCH, check=CHECKS)
    verify("BASE", ["oldest"])
    git("switch", "-qc", "agent-a", base)
    a = commit("show high priority first", board=BOARD_A)
    verify("A", ["oldest", "priority"])
    git("switch", "-qc", "agent-b", base)
    b = commit("skip archived tasks", dispatch=DISPATCH_B)
    verify("B", ["oldest", "archive"])
    git("switch", "-qc", "integration", a)
    git("merge", "--no-ff", "-qm", "combine A and B", b)
    if (git("merge-base", a, b) != base or git("rev-parse", "HEAD^1") != a
            or git("rev-parse", "HEAD^2") != b or git("status", "--porcelain")):
        raise RuntimeError("Unexpected merge history or working tree")
    print("git_merge_exit=0")
    all_checks = ["oldest", "priority", "archive"]
    verify("MERGED", all_checks, expected_code=1)
    commit("separate filtering and ordering", board=FIXED_BOARD, dispatch=FIXED_DISPATCH)
    verify("FIXED", all_checks)
    print("DEMO OK")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        demo(Path(tmp))
