"""抓取 data/skills.json 內每個專案的最新星數，存到 data/stars.json 與 data/history/。

用法：python scripts/update_stars.py
"""
import datetime
import sys

from common import TOKEN, github, load, save


def main():
    skills = load("skills.json")
    if not TOKEN and len(skills) > 55:
        print("提醒：未設定 GITHUB_TOKEN，未登入的 API 每小時只能呼叫 60 次，可能抓不完。")
    old = load("stars.json")["stars"]
    stars, missing = {}, []
    for i, s in enumerate(skills, 1):
        repo = s["repo"]
        info = github("repos/" + repo)
        if info is None:
            missing.append(repo)
            stars[repo] = old.get(repo, 0)
        else:
            stars[repo] = info["stargazers_count"]
            if info["full_name"] != repo:
                print(f"  {repo} 已改名為 {info['full_name']}，請更新 skills.json")
        print(f"[{i}/{len(skills)}] {repo}: {stars[repo]:,}")
    today = datetime.date.today().isoformat()
    save("stars.json", {"date": today, "stars": stars})
    save(f"history/{today}.json", stars)
    if missing:
        print("找不到（可能已刪除或改為私有）：", ", ".join(missing))
    print(f"完成，已寫入 data/stars.json（{today}）。接著執行 python scripts/build.py")


if __name__ == "__main__":
    sys.exit(main())
