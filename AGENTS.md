# AGENTS.md — Star Manager Skill

> AI Agent 入口文档。按此流程清理和分类 GitHub Starred 仓库。

## 概述

对指定 GitHub 用户的所有 Starred 仓库进行：
1. 拉取全部 starred 列表
2. 按关键词自动分类（17 个类别）
3. 人工审核未分类项 → 追加关键词 / 手工修正
4. 同步到 GitHub Star Lists
5. 生成报告

## 前置条件

- `gh` CLI 已安装并登录
- Token 必须有 `user` scope（用于操作 Star Lists）
- 当前工作目录为项目根目录

## 认证检查

```bash
gh auth status
# 确认 Scopes 包含 'user'，如果没有：
#   unset GH_TOKEN
#   gh auth login --scopes "user,gist,read:org,repo,workflow" -h github.com -w
#   gh auth switch --user <目标账号>
TOKEN=$(gh auth token --hostname github.com --user <目标账号>)
```

## 执行流程

### Step 1: Fetch Stars

```bash
bash steps/01-fetch-stars.sh <username>
```

功能：用 `gh api users/<username>/starred` 分页拉取全部 stars。
输出：`output/starred.json`

### Step 2: Classify

```bash
python3 steps/02-classify.py
```

功能：按 `config/categories.py` 中的关键词，3 轮渐进式分类。
- Round 1: 匹配名称 + Topics + 描述（阈值 2）
- Round 2: 仅匹配描述（阈值 1）  
- Round 3: 抓取 README 匹配（阈值 1，仅无描述仓库）

输出：`output/classified.json`、`output/other.txt`

**审核 Other 类别：**
读取 `output/other.txt`，判断是否有可追加的关键词。
修改 `config/categories.py` 中的 `CATEGORIES` 字典，然后重新运行 Step 2。

### Step 3: Manual Fixes

对于反复无法匹配的 repo，写入 `data/manual_fixes.json`：

```json
{
  "owner/repo-name": "category-key",
  "owner/another-repo": "category-key"
}
```

然后重新运行 Step 2，脚本会自动应用手工修正。

### Step 4: Sync to GitHub Lists

```bash
TOKEN=$(gh auth token --hostname github.com --user <目标账号>)
GH_USER_TOKEN=$TOKEN python3 steps/03-sync-lists.py
```

功能：删除旧的 Lists → 创建 18 个分类 Lists → 逐个添加 repo。

支持断点续传：进度保存在 `/tmp/star_add_progress_v2.json`，中断后重新运行会自动跳过已处理的 repo。

### Step 5: Generate Report

```bash
python3 steps/04-generate-report.py
```

输出：`output/report.md`

## 分类规则修改

编辑 `config/categories.py` 中的 `CATEGORIES` 字典：

```python
CATEGORIES = {
    "category-key": {
        "emoji": "🔧",
        "label": "显示名称",
        "kw": ["关键词1", "关键词2"],
    },
}
```

- 关键词是**子串匹配**（不要求完整单词）
- Round 1 中：名称匹配 +3 分，Topics 匹配 +2 分，描述匹配 +1 分，阈值 2
- 添加关键词后重新运行 Step 2 即可

## 类别列表

| Key | 显示名 | 说明 |
|-----|--------|------|
| llm-ai | LLM / AI / Agent | ChatGPT, Claude, LLM, RAG, Agent |
| sd-image | Stable Diffusion / 图像生成 | ComfyUI, SD, 图像生成 |
| sys-tools | 系统工具 / 硬件 | macOS, Linux, 驱动, 硬件 |
| network | 网络 / 代理 / 安全 | Proxy, VPN, 防火墙 |
| python | Python 工具生态 | Django, Flask, Scrapy |
| ml-dl | 机器学习 / 深度学习 | PyTorch, TensorFlow |
| frontend | 前端 / UI | React, Vue, CSS |
| devops | DevOps / 基础设施 | Docker, K8s, CI/CD |
| editor-text | 编辑器 / 文本处理 | Markdown, PDF, LSP |
| go | Go 生态 | Gin, Gorm, Golang |
| audio-tts | 音频 / TTS / 语音 | Whisper, TTS, ASR |
| database | 数据库 | PostgreSQL, Redis, Kafka |
| cloud-api | 云服务 / API | AWS, GCP, Serverless |
| game | 游戏 / 3D | Unity, 3D 打印 |
| reference-data | 参考数据 / 文本集合 | 语料库、对照表 |
| crypto | Crypto / Web3 | Bitcoin, Ethereum |
| rust | Rust 生态 | Rust, Cargo |
| other | 其他 / 未分类 | 默认值 |

## 已知问题

1. **认证切换**：Python 子进程调用 `gh` 可能丢失 `user` scope。推荐用 `steps/03-sync-lists.py`（API Token 直连，不用 gh 子进程）。
2. **API 限流**：3,000+ 次 mutation 约需 5-10 分钟。进度文件支持断点续传。
3. **关键词过拟合**：不要为 1 个 repo 添加专属关键词。超过 10 个无法匹配时考虑新建类别。

## 输出文件

| 文件 | 说明 |
|------|------|
| `output/starred.json` | 原始 API 数据 |
| `output/classified.json` | 分类结果 |
| `output/other.txt` | 未分类清单 |
| `output/report.md` | 分类报告 |
| `data/manual_fixes.json` | 手工修正记录 |
