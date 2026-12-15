from datetime import date, timedelta
import sys

due = date(2026, 8, 10)


def proposed(days):
    return due - timedelta(days=days or 3)


def fixed(days):
    return due - timedelta(days=3 if days is None else days)


# 固定需求给出的日期，独立于待测函数
original = [(None, "2026-08-07"), (1, "2026-08-09")]
extended = original + [(0, "2026-08-10")]

# 故意让测试照抄错误逻辑，作为对照
mirror = [(d, (due - timedelta(days=d or 3)).isoformat())
          for d, _ in extended]

stages = {
    "baseline": (proposed, original),
    "mirror": (proposed, mirror),
    "regression": (proposed, extended),
    "fixed": (fixed, extended),
}

if len(sys.argv) != 2 or sys.argv[1] not in stages:
    sys.exit("Choose baseline, mirror, regression or fixed")

stage = sys.argv[1]
calculate, cases = stages[stage]
passed = 0
for days, expected in cases:
    actual = calculate(days).isoformat()
    ok = actual == expected
    passed += int(ok)
    status = "PASS" if ok else "FAIL"
    print(f"{status} days={days} expected={expected} actual={actual}")

print(f"{stage}: {passed}/{len(cases)} passed")
sys.exit(0 if passed == len(cases) else 1)
