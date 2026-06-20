# ⭐ Star Manager

> AI Agent 驱动的 GitHub Starred 仓库自动分类与管理工具。

自动拉取、分类、整理你的 GitHub Stars，并同步到 GitHub Star Lists。

## 快速开始

```bash
# 1. 拉取 stars
bash steps/01-fetch-stars.sh <你的GitHub用户名>

# 2. 自动分类
python3 steps/02-classify.py

# 3. 检查未分类项 → 修改 config/categories.py → 重新运行 step 2
# 4. 手工修正 → 编辑 data/manual_fixes.json

# 5. 同步到 GitHub Star Lists
TOKEN=$(gh auth token --hostname github.com)
GH_USER_TOKEN=$TOKEN python3 steps/03-sync-lists.py

# 6. 生成报告
python3 steps/04-generate-report.py
```

## 前置要求

- `gh` CLI (>= 2.0)
- Python 3.8+
- GitHub Token with `user` scope

```bash
gh auth login --scopes "user,gist,read:org,repo,workflow" -h github.com -w
```

## 架构

```
├── AGENTS.md              ← AI Agent 入口：执行流程、规则说明
├── steps/
│   ├── 01-fetch-stars.sh   # gh 拉取 starred 列表
│   ├── 02-classify.py      # 3 轮渐进式分类引擎
│   ├── 03-sync-lists.py    # 同步到 GitHub Lists
│   └── 04-generate-report.py
├── config/
│   └── categories.py       # 分类规则（AI 可修改）
├── lib/
│   ├── gh_utils.py         # GitHub API 工具
│   └── classifier.py       # 分类逻辑
└── data/
    └── manual_fixes.json   # 手工修正记录
```

## License

MIT
