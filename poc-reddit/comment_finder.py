"""comment_finder.py - 扫目标 sub, 找早期评论机会

策略: 帖子越新 + 评论越少 = 评论的 ROI 越高
公式: score = (1 / (age_min + 1)) * 100  -  num_comments * 2

输出 markdown 列表, 便于人挑选回复.

用法:
    python3 comment_finder.py                       # 默认 subs
    python3 comment_finder.py --subs sub1,sub2 ...
    python3 comment_finder.py --max-age 30          # 30 分钟内
"""
import argparse
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone

DEFAULT_SUBS = [
    "sideproject", "selfhosted", "ClaudeAI", "LocalLLaMA",
    "indiehackers", "AmazonSeller", "Entrepreneur",
    "smallbusiness", "ChatGPT", "MachineLearning",
]


def fetch_new(sub, limit=25):
    req = urllib.request.Request(
        f"https://www.reddit.com/r/{sub}/new.json?limit={limit}",
        headers={"User-Agent": "comment-finder/1.0 (personal)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.load(r)["data"]["children"]
    except Exception as e:
        print(f"[!] {sub} fetch fail: {e}", file=sys.stderr)
        return []


def score_post(p, now_utc):
    age_min = (now_utc - p["created_utc"]) / 60
    if age_min < 0:
        age_min = 0
    return (100 / (age_min + 1)) - (p["num_comments"] * 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subs", default=",".join(DEFAULT_SUBS))
    ap.add_argument("--max-age", type=int, default=60, help="最大帖龄(min)")
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()

    subs = [s.strip() for s in args.subs.split(",") if s.strip()]
    now = time.time()
    candidates = []

    for sub in subs:
        children = fetch_new(sub, limit=25)
        for c in children:
            d = c["data"]
            age_min = (now - d["created_utc"]) / 60
            if age_min > args.max_age:
                continue
            if d.get("over_18"):
                continue
            if d.get("stickied"):
                continue
            candidates.append({
                "sub": sub,
                "title": d["title"][:120],
                "age_min": round(age_min, 1),
                "score": d["score"],
                "num_comments": d["num_comments"],
                "url": "https://www.reddit.com" + d["permalink"],
                "selftext": (d.get("selftext") or "")[:300],
                "author": d.get("author"),
                "_rank": score_post(d, now),
            })
        time.sleep(0.5)  # 礼貌

    candidates.sort(key=lambda x: -x["_rank"])
    top = candidates[: args.top]

    print(f"\n# 评论机会 ({len(candidates)} 候选, 显示 top {len(top)})")
    print(f"扫描 {len(subs)} subs · max_age={args.max_age}min · {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    for i, p in enumerate(top, 1):
        print(f"## {i}. r/{p['sub']} · {p['age_min']}min · {p['num_comments']} 评论 · {p['score']} 赞")
        print(f"**{p['title']}**")
        print(f"u/{p['author']} · {p['url']}")
        if p["selftext"]:
            text = p["selftext"].replace("\n", " ").strip()
            print(f"> {text[:200]}{'...' if len(p['selftext']) > 200 else ''}")
        print()


if __name__ == "__main__":
    main()
