#!/bin/bash
# HONOR MagicOS install confirm helper
# 持续监听安装确认弹窗,自动点 "继续" + 勾选 + "继续安装"
# 用法: ./honor_auto_confirm.sh ACMF6R2310005167 &  然后跑 adb install

UDID="${1:-ACMF6R2310005167}"
TIMEOUT="${2:-180}"
END=$(($(date +%s) + TIMEOUT))

while [ $(date +%s) -lt $END ]; do
  TOP=$(adb -s "$UDID" shell dumpsys window 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | head -1)
  if echo "$TOP" | grep -q "packageinstaller"; then
    adb -s "$UDID" shell uiautomator dump /sdcard/_pi.xml 2>/dev/null >/dev/null
    DUMP=$(adb -s "$UDID" shell cat /sdcard/_pi.xml 2>/dev/null)
    # 第一道: "来历不明" 取消/继续
    if echo "$DUMP" | grep -q "来历不明的应用"; then
      adb -s "$UDID" shell input tap 775 2244
      sleep 1
      continue
    fi
    # 第二道: "未经荣耀安全审核" 勾选 + 继续安装
    if echo "$DUMP" | grep -q "未经荣耀"; then
      adb -s "$UDID" shell input tap 100 1964   # checkbox
      sleep 1
      adb -s "$UDID" shell input tap 780 2253   # 继续安装
      sleep 2
      continue
    fi
  fi
  sleep 1
done
