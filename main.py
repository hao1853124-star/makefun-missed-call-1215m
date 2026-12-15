#!/usr/bin/env python3
"""Validator for the missed-9-a.m.-call excuse.

The excuse is painfully plausible: nine minutes on mute in the wrong
meeting, nodding along with strangers, while the real call happened
elsewhere. This program keeps the line inside the 120-character gate,
checks the wrong-meeting details survive, bans the alarm-clock and
traffic lines the brief wants dodged, and writes the excuse to
/output/entry.txt.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.txt"
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
CAP = 120
DETAILS = ("nine minutes", "on mute", "wrong meeting", "total strangers")
STOCK = ("alarm", "traffic", "overslept", "my dog", "internet went down",
         "lost track of time", "double-booked")


def read_entry() -> str:
    raw = ENTRY.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("BOM detected; apologies start clean")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("no trailing newline; the excuse ends at the period")
    return raw.decode("utf-8")


def audit(line: str) -> list[str]:
    problems = []
    if "\n" in line or "\r" in line:
        problems.append("one line only; a paragraph is a confession")
    if not 1 <= len(line) <= CAP:
        problems.append(f"{len(line)} chars, cap is {CAP}")
    if not line.startswith("Sorry"):
        problems.append("own it from the first word: 'Sorry'")
    for detail in DETAILS:
        if detail not in line:
            problems.append(f"missing believable detail: {detail}")
    positions = [line.index(d) for d in DETAILS if d in line]
    if positions != sorted(positions):
        problems.append("duration, mute, wrong room, strangers: keep the order")
    for stock in STOCK:
        if stock in line.lower():
            problems.append(f"stock excuse banned: {stock}")
    if "nodding along" not in line:
        problems.append("the nodding is the sting; keep it")
    if not line.endswith("."):
        problems.append("end with a full stop, not a plea")
    if not 12 <= len(line.split()) <= 22:
        problems.append("believable in one breath, funny in the same one")
    if "spent nine minutes" not in line:
        problems.append("the wasted nine minutes are the believable sting")
    return problems


def main() -> int:
    line = read_entry()
    problems = audit(line)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "entry.txt").write_text(line, encoding="utf-8")
    if (OUT / "entry.txt").read_bytes() != ENTRY.read_bytes():
        raise SystemExit("round-trip check failed: output bytes differ")
    print(f"OK: {len(line)} chars, wrong meeting confessed -> {OUT / 'entry.txt'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
