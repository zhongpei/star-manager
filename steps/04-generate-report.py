#!/usr/bin/env python3
"""
Step 4: Generate classification report.
"""
import json
import os
from collections import Counter
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT = os.path.join(PROJECT_ROOT, "output", "classified.json")
OUTPUT = os.path.join(PROJECT_ROOT, "output", "report.md")
CATEGORIES_PATH = os.path.join(PROJECT_ROOT, "config", "categories.py")

import importlib.util
spec = importlib.util.spec_from_file_location("categories", CATEGORIES_PATH)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
CATEGORIES = mod.CATEGORIES


def main():
    if not os.path.exists(INPUT):
        print(f"ERROR: {INPUT} not found. Run Step 2 first.")
        return

    with open(INPUT) as f:
        data = json.load(f)

    cats = Counter(r["category"] for r in data)
    langs = Counter(r["language"] or "(none)" for r in data)
    srcs = Counter(r["source"] for r in data)
    total = len(data)

    lines = []
    lines.append(f"# Star Classification Report\n")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    lines.append(f"Total repos: **{total}**\n")
    lines.append(f"## Category Distribution\n")
    lines.append("| # | Category | Count | % |")
    lines.append("|---|----------|-----:|---:|")
    for i, (c, n) in enumerate(sorted(cats.items(), key=lambda x: -x[1]), 1):
        ci = CATEGORIES.get(c, {"emoji": "❓", "label": c})
        lines.append(f"| {i} | {ci['emoji']} {ci['label']} | {n} | {n/total*100:.1f}% |")

    lines.append(f"\n## Top Languages\n")
    lines.append("| Language | Count |")
    lines.append("|----------|-----:|")
    for l, n in langs.most_common(15):
        lines.append(f"| {l} | {n} |")

    lines.append(f"\n## Classification Sources\n")
    lines.append("| Source | Count |")
    lines.append("|--------|-----:|")
    for s, n in srcs.most_common():
        lines.append(f"| {s} | {n} |")

    with open(OUTPUT, "w") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Report saved: {OUTPUT}")


if __name__ == "__main__":
    main()
