# matrix-mvp

50 台手机社交矩阵 MVP。Reddit / TikTok / Instagram / Facebook 账号 warmup + 自动化运营。

## 项目结构

```
matrix-mvp/
├── apks/                          APK 安装相关
│   └── honor_auto_confirm.sh      HONOR MagicOS 装包自动确认助手 (绕过两道弹窗)
├── poc-reddit/                    Reddit 自动化 POC
│   ├── human_browse.py            模拟人浏览 + 投票 (warmup)
│   ├── karma_tracker.py           公共 API 拉 karma 趋势
│   ├── post_engine.py             通用发帖到指定 sub
│   ├── comment_finder.py          找发帖灵感
│   ├── delete_and_repost.py       删自己的帖子并重发
│   ├── daily.sh                   cron 入口
│   └── README.md                  Reddit 子项目说明
├── docs/                          调研文档
│   ├── B-browser-multilogin-comparison.md
│   ├── C-mac-multi-iphone-control.md
│   └── D-execution-checklist.md
└── scripts/
    └── check_ip_reputation.sh     IP 信誉检查
```

## 硬件 / 环境

- HONOR ANY-AN00 / MagicOS 7 / Android 13 / SDK 33 / arm64-v8a
- UDID: `ACMF6R2310005167`
- Appium UiAutomator2 driver on `:4723`
- macOS host + adb

## 已知约束

- Reddit Android post detail 页对 AccessibilityService 完全锁死 (Compose UI 反爬)。只能发新帖,不能发评论。
- HONOR 无 GMS,需要 Google 登录的 app 走 Google 登录会失败 (TT / IG 的 Google 登录入口不可用)。
- HONOR 装第三方 APK 弹两道阻拦,用 `apks/honor_auto_confirm.sh` 自动确认。

## App 安装清单 (2026-05-25)

| App | Package | Version | Source |
|---|---|---|---|
| Reddit | com.reddit.frontpage | (预装) | - |
| TikTok | com.ss.android.ugc.trill | 45.2.3 | APKMirror .apkm |
| Instagram | com.instagram.android | 430.0.0.53.80 | APKMirror .apkm |
| Facebook | com.facebook.katana | 562.0.0.51.73 | APKMirror .apk |
