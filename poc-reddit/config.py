"""PoC 配置。跑前用 `adb devices` 拿 UDID 填进来。"""

DEVICE_UDID = None  # 先留空，启动时自动取第一个设备
APPIUM_URL = "http://localhost:4723"

REDDIT_PACKAGE = "com.reddit.frontpage"
REDDIT_LAUNCH_ACTIVITY = "com.reddit.launch.main.MainActivity"

POST_TARGET_SUBREDDIT = "r/test"
POST_TITLE = "Testing automation framework"
POST_BODY = (
    "Hey reddit, just running a quick test to see how things work here. "
    "Got my coffee ready and figured I'd say hi to the community."
)

HUMAN_MIN_DELAY = 0.4
HUMAN_MAX_DELAY = 2.1
TYPO_RATE = 0.06
