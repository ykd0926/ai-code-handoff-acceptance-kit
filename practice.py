"""Check three synthetic code handoff exercises in a fresh local folder."""
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp

ROOT = Path(__file__).resolve().parent


def main():
    dest = Path(mkdtemp(prefix="practice-", dir=str(ROOT)))
    print("Evidence: " + dest.name)
    checks = [
        ("receipts", "run_demo.py", [], 0,
         ["pass: exit=0, reproduced=True", "fail: exit=1, reproduced=True",
          "blocked: exit=2, reproduced=True"]),
        ("baseline", "review_reminder.py", ["baseline"], 0, ["baseline: 2/2 passed"]),
        ("mirror", "review_reminder.py", ["mirror"], 0,
         ["PASS days=0 expected=2026-08-07 actual=2026-08-07", "mirror: 3/3 passed"]),
        ("regression", "review_reminder.py", ["regression"], 1,
         ["FAIL days=0 expected=2026-08-10 actual=2026-08-07", "regression: 2/3 passed"]),
        ("fixed", "review_reminder.py", ["fixed"], 0,
         ["PASS days=0 expected=2026-08-10 actual=2026-08-10", "fixed: 3/3 passed"]),
        ("merge", "merge_demo.py", [], 0,
         ["git_merge_exit=0", "oldest expected=T01 actual=T02 FAIL", "test_exit=1", "DEMO OK"]),
    ]
    success = True
    for label, script, args, code, wanted in checks:
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / script), *args],
                           cwd=dest, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        ok = r.returncode == code and all(x in r.stdout.splitlines() for x in wanted)
        summary = f"{label} exit={r.returncode} expected={code} reproduced={ok}"
        print(summary)
        (dest / (label + ".log")).write_text(
            "python " + " ".join([script] + args) + "\n" + summary +
            "\n[stdout]\n" + r.stdout + "\n[stderr]\n" + r.stderr, encoding="utf-8")
        success = success and ok
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
