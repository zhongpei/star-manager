"""
分类规则定义。
AI Agent 可以修改此文件来调整分类关键词。

格式：
  CATEGORIES = {
    "category-key": {
      "emoji": "🔧",        # 显示用 emoji
      "label": "类别名称",    # 显示名称
      "kw": ["关键词"],       # 关键词列表（子串匹配）
    },
  }
"""

CATEGORIES = {
    "other":        {"emoji": "❓", "label": "其他 / 未分类", "kw": []},

    "llm-ai":       {"emoji": "🧠", "label": "LLM / AI / Agent", "kw": [
        "llm", "chatgpt", "gpt", "openai", "claude", "anthropic",
        "deepseek", "qwen", "chatglm", "llama", "mistral",
        "rag", "langchain", "embedding", "retrieval",
        "agent", "agentic", "multi-agent",
        "prompt", "nlp", "transformer", "inference",
        "codex", "mcp", "cursor", "windsurf",
    ]},

    "sd-image":     {"emoji": "🎨", "label": "Stable Diffusion / 图像生成", "kw": [
        "stable diffusion", "sdxl", "comfyui", "comfy ui",
        "dreambooth", "lora", "controlnet",
        "text-to-image", "image generation", "diffuser",
        "sd-webui", "prompt generator",
        "inpaint", "outpaint",
        "video generation", "video gen",
    ]},

    "python":       {"emoji": "🐍", "label": "Python 工具生态", "kw": [
        "django", "flask", "fastapi", "aiohttp",
        "pytest", "scrapy", "celery",
        "pandas", "numpy", "scipy", "matplotlib",
        "sqlalchemy", "pydantic",
        "python", "jupyter",
        "crawler", "scraper", "spider",
    ]},

    "go":           {"emoji": "🐹", "label": "Go 生态", "kw": [
        "gin", "gorm", "echo", "fiber", "cobra", "viper",
        "golang", "go-", "goroutine",
    ]},

    "devops":       {"emoji": "🐳", "label": "DevOps / 基础设施", "kw": [
        "docker", "compose", "kubernetes", "k8s",
        "devops", "jenkins", "ansible", "terraform",
        "prometheus", "grafana", "nginx",
    ]},

    "sys-tools":    {"emoji": "🔧", "label": "系统工具 / 硬件", "kw": [
        "macos", "windows", "linux", "ubuntu",
        "hackintosh", "opencore", "shell", "bash", "zsh",
        "terminal", "tmux", "dotfiles", "font", "keyboard",
        "neovim", "vim", "helix",
        "homebrew", "brew",
        "ios", "swift", "iphone",
        "pi-", "pi ",
        "chromium", "browser",
        "wechat",
    ]},

    "network":      {"emoji": "🌐", "label": "网络 / 代理 / 安全", "kw": [
        "proxy", "shadowsocks", "v2ray", "trojan", "wireguard",
        "clash", "surge", "vpn",
        "dns", "adguard", "firewall", "security",
        "captcha",
    ]},

    "ml-dl":        {"emoji": "📊", "label": "机器学习 / 深度学习", "kw": [
        "pytorch", "torch", "tensorflow", "keras",
        "deep learning", "machine learning",
        "neural", "cnn", "rnn", "gan",
        "reinforcement", "rl",
        "dataset", "fine-tune", "finetune", "fine-tuning",
        "quantization", "onnx", "tensorrt",
        "huggingface", "transformers",
        "recommender", "recommendation",
    ]},

    "rust":         {"emoji": "🦀", "label": "Rust 生态", "kw": [
        "rust", "cargo", "tokio", "actix", "axum",
        "serde", "clap", "ratatui",
    ]},

    "audio-tts":    {"emoji": "🎵", "label": "音频 / TTS / 语音", "kw": [
        "tts", "text-to-speech", "voice", "speech", "audio",
        "whisper", "asr", "speech recognition",
        "vits", "svc", "vocoder",
        "stt", "music",
    ]},

    "frontend":     {"emoji": "🖥️", "label": "前端 / UI", "kw": [
        "react", "vue", "angular", "svelte",
        "next.js", "nuxt", "tailwind", "bootstrap",
        "css", "typescript", "javascript",
        "electron", "tauri",
        "design", "ui", "ux",
    ]},

    "database":     {"emoji": "🗄️", "label": "数据库", "kw": [
        "postgresql", "postgres", "mysql", "sqlite", "mongodb",
        "redis", "elasticsearch", "kafka",
        "vector database", "vectordb",
    ]},

    "editor-text":  {"emoji": "📝", "label": "编辑器 / 文本处理", "kw": [
        "markdown", "editor", "pdf",
        "linter", "formatter", "syntax highlight",
        "diagram", "drawio",
        "document", "translation", "translate",
        "lsp", "emacs", "theme",
    ]},

    "cloud-api":    {"emoji": "☁️", "label": "云服务 / API", "kw": [
        "aws", "gcp", "azure", "aliyun", "cloudflare",
        "serverless", "api", "graphql", "grpc",
        "auth", "oauth", "jwt",
    ]},

    "game":         {"emoji": "🎮", "label": "游戏 / 3D", "kw": [
        "game", "gaming", "unity", "godot",
        "animation", "spline",
        "3d printer", "slicer",
    ]},

    "reference-data": {"emoji": "📚", "label": "参考数据 / 文本集合", "kw": [
        "joke", "jokes", "list of", "对照表", "数据库",
        "数据集", "data set", "笑话", "语料", "corpus",
        "汇总", "备份",
    ]},

    "crypto":       {"emoji": "🔗", "label": "Crypto / Web3", "kw": [
        "bitcoin", "ethereum", "solana", "web3", "blockchain",
        "crypto", "nft", "defi",
    ]},
}
