#!/bin/bash
# Step 1: Fetch all starred repos for a user
# Usage: bash steps/01-fetch-stars.sh <github-username>
set -euo pipefail

USER="${1:-zhongpei}"
OUTPUT="output/starred.json"
mkdir -p output

echo "Fetching starred repos for $USER..."
page=1
all=0

while true; do
  data=$(gh api "users/$USER/starred?per_page=100&page=$page" 2>/dev/null)
  count=$(echo "$data" | python3 -c "import sys,json; d=json.load(sys.stdin); print(len(d))" 2>/dev/null || echo "0")
  
  if [ "$count" -eq 0 ]; then
    break
  fi
  
  echo "$data" >> "$OUTPUT.tmp"
  all=$((all + count))
  echo "  Page $page: $count repos (total: $all)"
  page=$((page + 1))
  sleep 0.3
done

# Merge pages into valid JSON array
python3 -c "
import json
data = []
with open('$OUTPUT.tmp') as f:
  for line in f:
    line = line.strip()
    if line:
      data.extend(json.loads(line))
with open('$OUTPUT', 'w') as f:
  json.dump(data, f, ensure_ascii=False, indent=2)
" 2>/dev/null

rm -f "$OUTPUT.tmp"
echo "Saved $all repos to $OUTPUT"
