#!/usr/bin/env python
"""Embed inputs/data/icons.json into solution/data.js (zero-dependency static runtime)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "inputs", "data", "icons.json")
DST = os.path.join(ROOT, "solution", "data.js")


def main():
    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)
    with open(DST, "w", encoding="utf-8", newline="\n") as f:
        f.write("/* Auto-generated from inputs/data/icons.json by tools/build_data_js.py. */\n")
        f.write("window.ICON_SPEC = ")
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print("wrote", DST, len(data["icons"]), "icons")


if __name__ == "__main__":
    main()
