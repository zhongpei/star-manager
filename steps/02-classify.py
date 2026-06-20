#!/usr/bin/env python3
"""
Step 2: Classify starred repos by keywords.
3 rounds: keywords → description → README.
Reads config/categories.py for category definitions.
Applies manual_fixes.json for hand-classified repos.
"""
import json
import os
import sys
import time
import base64
import subprocess
from collections import Counter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "config"))

INPUT = os.path.join(PROJECT_ROOT, "output", "starred.json")
OUTPUT = os.path.join(PROJECT_ROOT, "output", "classified.json")
OTHER_TXT = os.path.join(PROJECT_ROOT, "output", "other.txt")
MANUAL_FIXES = os.path.join(PROJECT_ROOT, "data", "manual_fixes.json")
CATEGORIES_PATH = os.path.join(PROJECT_ROOT, "config", "categories.py")

# Import categories (reload-friendly)
spec = importlib.util.spec_from_file_location("categories", CATEGORIES_PATH)
categories_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(categories_mod)
CATEGORIES = categories_mod.CATEGORIES


def classify(repo, round_num=1, readme_text=""):
    name = (repo.get("name") or "").lower()
    full_name = (repo.get("full_name") or "").lower()
    desc = (repo.get("description") or "").lower()
    topics = [t.lower() for t in repo.get("topics", [])]
    text_name = f"{full_name} {name}"

    best_cat = "other"
    best_score = 0
    best_source = "unmatched"

    for cat_key, cat in CATEGORIES.items():
        if cat_key == "other":
            continue
        score = 0
        src = ""

        for kw in cat["kw"]:
            kwl = kw.lower()

            if round_num == 1:
                if kwl in text_name:
                    score += 3; src = "name"
                if any(kwl in t for t in topics):
                    score += 2; src = "topic"
                if kwl in desc:
                    score += 1; src = "desc"
            elif round_num == 2:
                if kwl in desc:
                    score += 1; src = "desc"
            elif round_num == 3:
                if readme_text and kwl in readme_text.lower():
                    score += 1; src = "readme"

        if score > best_score:
            best_score = score
            best_cat = cat_key
            best_source = src

    threshold = 2 if round_num == 1 else 1
    if best_score < threshold:
        return ("other", 0, "unmatched")
    return (best_cat, best_score, best_source)


def fetch_readme(full_name):
    for _ in range(2):
        r = subprocess.run(
            ["gh", "api", f"repos/{full_name}/readme"],
            capture_output=True, text=True, timeout=15)
        if r.returncode == 0:
            try:
                data = json.loads(r.stdout)
                if data.get("content"):
                    return base64.b64decode(data["content"]).decode("utf-8", errors="replace")[:2000]
            except Exception:
                pass
            return ""
        time.sleep(1)
    return ""


def load_manual_fixes():
    if os.path.exists(MANUAL_FIXES):
        with open(MANUAL_FIXES) as f:
            return json.load(f)
    return {}


def main():
    if not os.path.exists(INPUT):
        print(f"[ERROR] Run Step 1 first: {INPUT} not found")
        sys.exit(1)

    with open(INPUT) as f:
        data = json.load(f)

    manual_fixes = load_manual_fixes()
    print(f"Total: {len(data)}, manual fixes: {len(manual_fixes)}")

    # Round 1: keywords on name + topics + desc
    results = []
    other_r1 = []
    for repo in data:
        cat, score, source = classify(repo, round_num=1)
        desc = (repo.get("description") or "")[:300]
        full_name = repo.get("full_name", "?")

        # Apply manual fix
        if full_name in manual_fixes:
            cat = manual_fixes[full_name]
            source = "manual"

        entry = {
            "full_name": full_name,
            "name": repo.get("name", "?"),
            "description": desc,
            "topics": repo.get("topics", []),
            "language": repo.get("language"),
            "html_url": repo.get("html_url", ""),
            "stargazers_count": repo.get("stargazers_count", 0),
            "node_id": repo.get("node_id", ""),
            "category": cat,
            "score": score,
            "source": source,
        }
        results.append(entry)
        if cat == "other":
            other_r1.append(entry)

    r1 = len(data) - len(other_r1)
    print(f"  Round 1: {r1} matched, {len(other_r1)} other")

    # Round 2: description matching
    other_r2 = []
    for entry in other_r1:
        repo = next(r for r in data if r.get("full_name") == entry["full_name"])
        cat, score, source = classify(repo, round_num=2)
        if cat != "other":
            entry["category"] = cat
            entry["score"] = score
            entry["source"] = f"{source}(r2)"
        else:
            other_r2.append(entry)

    r2 = len(other_r1) - len(other_r2)
    print(f"  Round 2: {r2} matched, {len(other_r2)} other")

    # Round 3: README for repos without description
    r3 = 0
    no_desc = [e for e in other_r2 if not e.get("description") or e["description"] in ("", "-")]
    with_desc = [e for e in other_r2 if e.get("description") and e["description"] not in ("", "-")]
    other_final = list(with_desc)

    if no_desc:
        print(f"  Round 3: fetching README for {len(no_desc)} repos...")
        for i, entry in enumerate(no_desc, 1):
            fn = entry["full_name"]
            print(f"    [{i}/{len(no_desc)}] {fn}...", end=" ", flush=True)
            readme = fetch_readme(fn)
            if readme:
                repo = next(r for r in data if r.get("full_name") == fn)
                cat, score, source = classify(repo, round_num=3, readme_text=readme)
                if cat != "other":
                    entry["category"] = cat
                    entry["score"] = score
                    entry["source"] = f"{source}(r3)"
                    r3 += 1
                    print(f"-> {cat}")
                else:
                    other_final.append(entry)
                    print("-> still other")
            else:
                other_final.append(entry)
                print("-> no README")
            if i % 30 == 0:
                time.sleep(1)

    print(f"  Round 3: {r3} matched, {len(other_final)} still other")
    print(f"  Total classified: {len(data) - len(other_final)}")

    # Save
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    with open(OTHER_TXT, "w") as f:
        f.write(f"Unclassified: {len(other_final)}\n\n")
        for i, r in enumerate(other_final, 1):
            f.write(f"[{i:>4}] {r['full_name']}\n")
            f.write(f"      Desc: {r.get('description', '-')}\n")
            f.write(f"      URL:  {r['html_url']}\n\n")

    print(f"Saved: {OUTPUT}")
    if other_final:
        print(f"Review: {OTHER_TXT} ({len(other_final)} unclassified)")
    print(f"\n=== Category Distribution ===")
    cats = Counter(r["category"] for r in results)
    for c, n in sorted(cats.items(), key=lambda x: -x[1]):
        ci = CATEGORIES.get(c, {"emoji": "❓", "label": c})
        print(f"  {ci['emoji']} {ci['label']:<30} {n}")


if __name__ == "__main__":
    import importlib.util
    main()
