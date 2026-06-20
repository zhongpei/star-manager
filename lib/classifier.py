"""分类引擎核心逻辑。"""
import importlib.util
import os
import sys
import base64
import subprocess
import time


def load_categories(categories_path):
    """从 config/categories.py 加载分类规则。"""
    spec = importlib.util.spec_from_file_location("categories", categories_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CATEGORIES


def classify(repo, categories, round_num=1, readme_text=""):
    """对单个 repo 进行分类。"""
    name = (repo.get("name") or "").lower()
    full_name = (repo.get("full_name") or "").lower()
    desc = (repo.get("description") or "").lower()
    topics = [t.lower() for t in repo.get("topics", [])]
    text_name = f"{full_name} {name}"

    best_cat = "other"
    best_score = 0
    best_source = "unmatched"

    for cat_key, cat in categories.items():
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
    """获取 README 前 2000 字符。"""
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
