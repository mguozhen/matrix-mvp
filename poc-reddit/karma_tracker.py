"""karma_tracker.py - 拉 Reddit 公共 API, 记录 karma 趋势

用法:
    python3 karma_tracker.py               # 拉一次, 追加到 CSV
    python3 karma_tracker.py --show        # 看最近 20 条 + 增长率
"""
import argparse
import csv
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

USER = "vocAiInc"
CSV_PATH = "/Users/guozhen/matrix-mvp/poc-reddit/karma_history.csv"
GOAL = 1000


def fetch_karma(user):
    req = urllib.request.Request(
        f"https://www.reddit.com/user/{user}/about.json",
        headers={"User-Agent": "karma-tracker/1.0 (personal)"},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)["data"]
    return {
        "link_karma": data.get("link_karma", 0),
        "comment_karma": data.get("comment_karma", 0),
        "total_karma": data.get("total_karma", 0),
        "created_utc": int(data.get("created_utc", 0)),
    }


def append_row(row):
    new = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["ts", "link_karma", "comment_karma", "total_karma"])
        w.writerow([row["ts"], row["link_karma"], row["comment_karma"], row["total_karma"]])


def show_recent():
    if not os.path.exists(CSV_PATH):
        print("(no history yet)")
        return
    with open(CSV_PATH) as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("(empty)")
        return
    print(f"  最近 {min(20, len(rows))} 条:")
    for r in rows[-20:]:
        print(f"    {r['ts']} | link={r['link_karma']:>4} comment={r['comment_karma']:>4} total={r['total_karma']:>4}")
    cur = int(rows[-1]["total_karma"])
    first = int(rows[0]["total_karma"])
    delta = cur - first
    days = (datetime.fromisoformat(rows[-1]["ts"]) - datetime.fromisoformat(rows[0]["ts"])).total_seconds() / 86400
    print()
    print(f"  累计 {len(rows)} 个采样点, 跨度 {days:.1f} 天")
    print(f"  当前 total = {cur}, 起点 = {first}, Δ = {delta:+d}")
    if days > 0.5 and delta > 0:
        rate = delta / days
        remaining = GOAL - cur
        eta_days = remaining / rate if rate > 0 else float("inf")
        print(f"  增速 ≈ {rate:.1f} karma/day")
        print(f"  距 {GOAL} 还差 {remaining}, ETA ≈ {eta_days:.0f} 天")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()

    if args.show:
        show_recent()
        return

    k = fetch_karma(USER)
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    k["ts"] = ts
    append_row(k)
    remaining = GOAL - k["total_karma"]
    pct = 100 * k["total_karma"] / GOAL
    print(f"[{ts}] link={k['link_karma']} comment={k['comment_karma']} total={k['total_karma']} ({pct:.1f}% of {GOAL}, 还差 {remaining})")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)
