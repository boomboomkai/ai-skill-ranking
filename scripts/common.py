"""共用函式：讀寫資料、呼叫 GitHub API。只用 Python 標準函式庫。"""
import json
import os
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def save(name, obj):
    path = DATA / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _token():
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok
    if shutil.which("gh"):
        try:
            out = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10)
            if out.returncode == 0 and out.stdout.strip():
                return out.stdout.strip()
        except Exception:
            pass
    return None


TOKEN = _token()


def github(path):
    """GET https://api.github.com/<path>，回傳 JSON；找不到時回傳 None。"""
    req = urllib.request.Request("https://api.github.com/" + path.lstrip("/"))
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "ai-skill-ranking")
    if TOKEN:
        req.add_header("Authorization", "Bearer " + TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        if e.code in (403, 429):
            raise SystemExit(
                "GitHub API 達到次數上限。請設定 GITHUB_TOKEN 環境變數，或先執行 gh auth login。"
            )
        raise
