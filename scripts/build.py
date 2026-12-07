"""由 data/ 產生 docs/index.html（互動網頁）與 RANKING.md（Markdown 排行榜）。

用法：python scripts/build.py
"""
import json
from pathlib import Path

from common import ROOT, load


def week_change(stars):
    """和約 7 天前（或最早）的歷史紀錄比，回傳每個專案的增星數。"""
    hist = sorted((ROOT / "data" / "history").glob("*.json"))
    if len(hist) < 2:
        return {}
    latest = hist[-1].stem
    import datetime
    d0 = datetime.date.fromisoformat(latest) - datetime.timedelta(days=7)
    base = [h for h in hist if h.stem <= d0.isoformat()]
    ref = base[-1] if base else hist[0]
    if ref == hist[-1]:
        return {}
    old = json.loads(ref.read_text(encoding="utf-8"))
    return {r: s - old[r] for r, s in stars.items() if r in old}


def main():
    cats = load("categories.json")
    skills = load("skills.json")
    st = load("stars.json")
    stars, date = st["stars"], st["date"]
    cat_ids = {c["id"] for c in cats}
    for s in skills:
        if s["category"] not in cat_ids:
            raise SystemExit(f"{s['repo']} 的分類 {s['category']} 不在 categories.json 裡")
    cname = {c["id"]: c["name"] for c in cats}
    rows = sorted(
        ({**s, "stars": stars.get(s["repo"], 0)} for s in skills), key=lambda r: -r["stars"]
    )
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    y, m, d = date.split("-")
    date_zh = f"{int(y)} 年 {int(m)} 月 {int(d)} 日"

    # 網頁
    wk = week_change(stars)
    ex_path = ROOT / "data" / "examples.json"
    examples = json.loads(ex_path.read_text(encoding="utf-8")) if ex_path.exists() else {}
    tpl = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
    C = {c["id"]: [c["name"], c["desc"], c["color"]] for c in cats}
    D = [[r["repo"], r["stars"], r["category"], r["desc"]] for r in rows]
    html = (
        tpl.replace("/*CATEGORIES*/{}", json.dumps(C, ensure_ascii=False))
        .replace("/*SKILLS*/[]", json.dumps(D, ensure_ascii=False))
        .replace("/*WEEKLY*/{}", json.dumps(wk, ensure_ascii=False))
        .replace("/*EXAMPLES*/{}", json.dumps(examples, ensure_ascii=False))
        .replace("/*DATE*/", date_zh)
    )
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(html, encoding="utf-8")

    # Markdown
    total = sum(r["stars"] for r in rows)
    out = [
        "# GitHub AI Skill 排行榜\n",
        "依 GitHub 星數排名的 Agent Skills（SKILL.md 格式，適用 Claude Code、Codex、Cursor、Gemini CLI 等）。  ",
        f"共收錄 {len(rows)} 個專案，分成 {len(cats)} 類。資料抓取於 {date_zh}。\n",
        "> 星數只代表熱度，不代表品質；安裝第三方 Skill 前請先閱讀 SKILL.md 與腳本。\n",
        f"## 總榜（全部 {len(rows)} 名）\n",
        "| 名次 | 專案 | 星數 | 週增 | 分類 | 功能說明 |",
        "|---:|---|---:|---:|---|---|",
    ]
    for r in rows:
        w = wk.get(r["repo"])
        ws = f"+{w:,}" if w and w > 0 else ("—" if w is None else f"{w:,}")
        out.append(
            f"| {r['rank']} | [{r['repo']}](https://github.com/{r['repo']}) | {r['stars']:,} | {ws} | {cname[r['category']]} | {r['desc']} |"
        )
    if wk:
        top = sorted(wk.items(), key=lambda x: -x[1])[:10]
        out += ["\n## 本週增星最多\n", "| 專案 | 週增星數 |", "|---|---:|"]
        out += [f"| [{r}](https://github.com/{r}) | +{v:,} |" for r, v in top]
    out += [
        "\n## 分類概覽\n",
        "| 分類 | 專案數 | 星數總和 | 佔比 | 說明 |",
        "|---|---:|---:|---:|---|",
    ]
    groups = []
    for c in cats:
        items = [r for r in rows if r["category"] == c["id"]]
        groups.append((sum(r["stars"] for r in items), c, items))
    groups.sort(key=lambda g: -g[0])
    for t, c, items in groups:
        out.append(f"| {c['name']} | {len(items)} | {t:,} | {round(t / total * 100)}% | {c['desc']} |")
    out.append("\n## 分類排行榜")
    for t, c, items in groups:
        out += [f"\n### {c['name']}\n", c["desc"] + "\n", "| 總榜名次 | 專案 | 星數 | 功能說明 |", "|---:|---|---:|---|"]
        out += [
            f"| #{r['rank']} | [{r['repo']}](https://github.com/{r['repo']}) | {r['stars']:,} | {r['desc']} |"
            for r in items
        ]
    (ROOT / "RANKING.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"已產生 docs/index.html 與 RANKING.md（{len(rows)} 個專案，{date_zh}）")


if __name__ == "__main__":
    main()
