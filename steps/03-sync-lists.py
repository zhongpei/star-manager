#!/usr/bin/env python3
"""
Step 3: Sync classified results to GitHub Star Lists.
Uses API Token directly (no gh subprocess) to avoid auth switching issues.

Usage:
  GH_USER_TOKEN=<token> python3 steps/03-sync-lists.py

Resume: progress saved in /tmp/star_add_progress_v2.json
"""
import json
import os
import sys
import time
from urllib.request import Request, urlopen

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT = os.path.join(PROJECT_ROOT, "output", "classified.json")
PROGRESS = "/tmp/star_add_progress_v2.json"
API = "https://api.github.com/graphql"

# Category → List name mapping
CAT_TO_LIST = {
    "llm-ai": "LLM-AI-Agent", "sd-image": "Stable-Diffusion-Image",
    "sys-tools": "System-Tools", "network": "Network-Proxy-Security",
    "python": "Python-Ecosystem", "ml-dl": "ML-Data-Science",
    "frontend": "Frontend-UI", "devops": "DevOps-Infra",
    "editor-text": "Editor-Text", "go": "Go-Ecosystem",
    "audio-tts": "Audio-TTS-Voice", "database": "Database",
    "cloud-api": "Cloud-API", "game": "Game-3D",
    "reference-data": "Reference-Data", "crypto": "Crypto-Web3",
    "rust": "Rust-Ecosystem", "other": "Unclassified",
}
LIST_NAMES = list(dict.fromkeys(CAT_TO_LIST.values()))


def gql(query):
    token = os.environ.get("GH_USER_TOKEN", "")
    if not token:
        print("ERROR: Set GH_USER_TOKEN env var")
        return None
    data = json.dumps({"query": query}).encode()
    req = Request(API, data=data,
                  headers={"Authorization": f"Bearer {token}",
                           "Content-Type": "application/json"})
    try:
        resp = urlopen(req, timeout=15)
        result = json.loads(resp.read())
        if "errors" in result:
            e = result["errors"][0]
            if e.get("type") == "INSUFFICIENT_SCOPES":
                print("  SCOPES ERROR — token lacks 'user' scope!")
            else:
                print(f"  API ERR: {e.get('message','?')[:120]}")
            return None
        return result
    except Exception as e:
        print(f"  HTTP ERR: {e}")
        return None


def delete_lists():
    print("[1/3] Delete existing lists...")
    r = gql("query { viewer { lists(first: 30) { nodes { id name } } } }")
    if not r:
        return False
    lists = r["data"]["viewer"]["lists"]["nodes"]
    for lst in lists:
        gql(f'mutation {{ deleteUserList(input: {{listId: "{lst["id"]}"}}) {{ clientMutationId }} }}')
        time.sleep(0.3)
    print(f"  Deleted {len(lists)} lists")
    return True


def create_lists():
    print("[2/3] Create new lists...")
    ids = {}
    for name in LIST_NAMES:
        r = gql(f'mutation {{ createUserList(input: {{name: "{name}", isPrivate: false}}) {{ list {{ id name }} }} }}')
        if r and r.get("data", {}).get("createUserList", {}).get("list"):
            ids[name] = r["data"]["createUserList"]["list"]["id"]
            print(f"  Created: {name}")
        else:
            print(f"  FAILED: {name}")
        time.sleep(0.3)
    return ids


def add_repos(list_ids):
    print("[3/3] Add repos to lists...")
    with open(INPUT) as f:
        data = json.load(f)

    processed = set()
    if os.path.exists(PROGRESS):
        with open(PROGRESS) as f:
            processed = set(json.load(f))
        print(f"  Resume: {len(processed)} already done")

    total = len(data)
    done, errors = 0, 0
    start = time.time()

    for i, repo in enumerate(data, 1):
        key = repo["full_name"]
        if key in processed:
            continue

        list_name = CAT_TO_LIST.get(repo["category"])
        node_id = repo.get("node_id", "")
        if not list_name or list_name not in list_ids or not node_id:
            errors += 1
            processed.add(key)
            with open(PROGRESS, "w") as f:
                json.dump(list(processed), f)
            continue

        q = f'mutation {{ updateUserListsForItem(input: {{itemId: "{node_id}", listIds: ["{list_ids[list_name]}"]}}) {{ clientMutationId }} }}'
        if gql(q):
            done += 1
        else:
            errors += 1

        processed.add(key)
        with open(PROGRESS, "w") as f:
            json.dump(list(processed), f)

        elapsed = time.time() - start
        rate = done / elapsed if elapsed > 0 else 0
        eta = (total - i) / rate if rate > 0 else 0
        if i % 100 == 0 or i == total:
            print(f"  [{i}/{total}] done={done}, err={errors}, rate={rate:.1f}/s, eta={eta:.0f}s")

        time.sleep(0.05)

    print(f"\n  Complete: {done} added, {errors} errors, {elapsed:.0f}s")


if __name__ == "__main__":
    if not os.path.exists(INPUT):
        print(f"ERROR: Run Step 2 first: {INPUT} not found")
        sys.exit(1)
    if delete_lists():
        ids = create_lists()
        if ids:
            add_repos(ids)
