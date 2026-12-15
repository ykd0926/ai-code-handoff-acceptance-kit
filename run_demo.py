"""Run all three acceptance modes and save their receipts and logs."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import mkdtemp


EXPECTED = {
    "pass": (0, "DEMO-FOLLOWUP PASS input=P04 expected=P04/12 actual=P04/12 checks=1"),
    "fail": (1, "DEMO-FOLLOWUP FAIL input=P04 expected=P04/12 actual=P03/24 checks=1"),
    "blocked": (2, "DEMO-FOLLOWUP BLOCKED step=load_fixture "
                 "missing=fixture-v1.json error=FileNotFoundError checks=0"),
}


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    worker = Path(__file__).with_name("verify_followup.py").resolve()
    metadata = {
        "case_id": "DEMO-FOLLOWUP",
        "scope": "synthetic_example",
        "author": "杨凯迪（Cody）",
        "organization": "深圳市千帆共创科技有限公司",
        "run_started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python_version": platform.python_version(),
        "operating_system": platform.system(),
        "case_script_sha256": sha256(worker.read_bytes()).hexdigest(),
    }

    receipts = Path("receipts")
    receipts.mkdir(exist_ok=True)
    run_dir = Path(mkdtemp(prefix="run-", dir=receipts.resolve()))
    cases = {}
    for mode, (expected_exit, expected_output) in EXPECTED.items():
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(worker), mode],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        reproduced = (result.returncode == expected_exit
                      and result.stdout.rstrip("\n") == expected_output
                      and result.stderr == "")
        log_name = f"{mode}.log"
        record_name = f"{mode}.json"
        (run_dir / log_name).write_text(
            f"[stdout]\n{result.stdout}\n[stderr]\n{result.stderr}", encoding="utf-8"
        )
        write_json(run_dir / record_name, {
            **metadata,
            "mode": mode,
            "reproduce_command": f"python verify_followup.py {mode}",
            "expected_exit_code": expected_exit,
            "actual_exit_code": result.returncode,
            "expected_output": expected_output,
            "actual_output": result.stdout.rstrip("\n"),
            "log_file": log_name,
            "reproduced": reproduced,
        })
        cases[mode] = {"receipt": record_name, "reproduced": reproduced}
        print(f"{mode}: exit={result.returncode}, reproduced={reproduced}")

    reproduced_all = all(case["reproduced"] for case in cases.values())
    write_json(run_dir / "summary.json", {
        **metadata,
        "cases": cases,
        "all_reproduced": reproduced_all,
    })
    print(f"Receipts: {run_dir.relative_to(Path.cwd().resolve())}")
    return 0 if reproduced_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
