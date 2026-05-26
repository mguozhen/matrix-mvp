#!/bin/bash
# daily.sh - vocAiInc karma 日常自运行
# 用法: 直接跑 (建议手动启动 Appium 后)
#       或 cron: 0 11,19 * * * /Users/guozhen/matrix-mvp/poc-reddit/daily.sh
#
# 行为:
# - 随机 0-30 min 延迟 (避免规律)
# - 跑 1 次 human_browse 会话
# - 拉 karma 数据
# - 显示进度 + ETA

set -e
cd "$(dirname "$0")"

LOG=/Users/guozhen/matrix-mvp/poc-reddit/daily.log
{
  echo "════════════════════════════════"
  echo "$(date '+%Y-%m-%d %H:%M:%S') daily run start"
  echo "════════════════════════════════"

  # 随机延迟 0-30 min (cron 反规律检测)
  DELAY=$((RANDOM % 1800))
  echo "[delay] $DELAY 秒"
  sleep $DELAY

  # 检查 Appium
  if ! curl -sf http://127.0.0.1:4723/status > /dev/null; then
    echo "[!] Appium 未运行,跳过 browse 部分"
  else
    echo "[browse] 启动 human_browse.py"
    python3 human_browse.py 2>&1 | tail -10
  fi

  # 拉 karma (不依赖 Appium)
  echo "[tracker] 记录 karma"
  python3 karma_tracker.py 2>&1

  # 显示趋势
  python3 karma_tracker.py --show 2>&1

  echo "$(date '+%H:%M:%S') done"
} >> "$LOG" 2>&1

echo "daily run logged to $LOG"
