"""搜尋 GitHub 上尚未收錄的 Skill 專案，列入 data/candidates.json 供人工審核。

用法：python scripts/discover.py [最低星數，預設 5000]
"""
import sys
import urllib.parse

from common import github, load, save

QUERIES = [
    "claude skills",
    "agent skills",
    "topic:claude-skills",
    "topic:agent-skills",
    "topic:claude-code-skills",
    "SKILL.md",
    "claude-code skill",
]


def main():
    min_stars = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    known = {s["repo"].lower() for s in load("skills.json")}
    try:
        ignored = {r.lower() for r in load("ignore.json")}
    except FileNotFoundError:
        ignored = set()
    found = {}
    for q in QUERIES:
        query = urllib.parse.quote(f"{q} stars:>={min_stars}")
        res = github(f"search/repositories?q={query}&sort=stars&order=desc&per_page=100") or {}
        for r in res.get("items", []):
            name = r["full_name"]
            if name.lower() in known or name.lower() in ignored:
                continue
            found[name] = {
                "repo": name,
                "stars": r["stargazers_count"],
                "description": r.get("description") or "",
                "url": r["html_url"],
            }
    cands = sorted(found.values(), key=lambda x: -x["stars"])
    save("candidates.json", cands)
    print(f"找到 {len(cands)} 個未收錄的候選專案（星數 ≥ {min_stars}），已寫入 data/candidates.json：")
    for c in cands[:30]:
        print(f"  {c['stars']:>8,}  {c['repo']}  {c['description'][:60]}")
    print("要收錄的請加進 data/skills.json（填 category 與 desc）；不收錄的可加進 data/ignore.json。")


if __name__ == "__main__":
    main()
