"""GitHub API 工具函数。封装 gh CLI 和 Token 两种调用方式。"""
import json
import os
import subprocess
from urllib.request import Request, urlopen

API = "https://api.github.com/graphql"


def get_token():
    """获取 GitHub Token。优先从环境变量读取，否则调用 gh CLI。"""
    token = os.environ.get("GH_USER_TOKEN", "")
    if not token:
        r = subprocess.run(
            ["gh", "auth", "token", "--hostname", "github.com"],
            capture_output=True, text=True, timeout=10)
        token = r.stdout.strip()
    return token


def gql_direct(query, token=None):
    """直接用 Token 调用 GraphQL API（推荐，无认证切换问题）。"""
    if not token:
        token = get_token()
    if not token:
        return None
    data = json.dumps({"query": query}).encode()
    req = Request(API, data=data,
                  headers={"Authorization": f"Bearer {token}",
                           "Content-Type": "application/json"})
    try:
        resp = urlopen(req, timeout=15)
        return json.loads(resp.read())
    except Exception:
        return None


def gql_gh(query):
    """通过 gh CLI 调用 GraphQL API。"""
    try:
        r = subprocess.run(
            ["gh", "api", "graphql", "-f", f"query={query}"],
            capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            return json.loads(r.stdout)
        return None
    except Exception:
        return None
