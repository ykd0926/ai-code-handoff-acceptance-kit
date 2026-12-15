"""Run one mode of the fictional acceptance case from the Zhihu article."""

from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory


def main():
    parser = ArgumentParser()
    parser.add_argument("mode", choices=("pass", "fail", "blocked"))
    mode = parser.parse_args().mode

    with TemporaryDirectory() as directory:
        fixture = Path(directory) / "fixture-v1.json"
        if mode != "blocked":
            fixture.write_text('{"P04": 12, "P03": 24}', encoding="utf-8")
        try:
            products = json.loads(fixture.read_text(encoding="utf-8"))
        except FileNotFoundError:
            print("DEMO-FOLLOWUP BLOCKED step=load_fixture "
                  "missing=fixture-v1.json error=FileNotFoundError checks=0")
            return 2

    selected = "P04"
    returned = "P03" if mode == "fail" else selected
    actual = (returned, products[returned])
    passed = actual == ("P04", 12)
    status = "PASS" if passed else "FAIL"
    print(f"DEMO-FOLLOWUP {status} input={selected} expected=P04/12 "
          f"actual={actual[0]}/{actual[1]} checks=1")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
