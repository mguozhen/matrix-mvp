"""human_browse.py - 模拟人浏览 Reddit (warmup, 不直接涨 karma)

策略:
- 随机选 3-5 个 sub
- 每个 sub 滚动 + 偶尔点开帖子 + 偶尔 upvote
- 高斯抖动所有时间间隔
- jsonl 日志便于回放分析

用法:
    python3 human_browse.py [--minutes N]
"""
import argparse
import json
import random
import subprocess
import sys
import time
from datetime import datetime

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

# ---- 配置区 ----
SUBS = [
    "sideproject", "selfhosted", "ClaudeAI", "LocalLLaMA",
    "Entrepreneur", "smallbusiness", "AmazonSeller",
    "Shopify", "ecommerce", "indiehackers",
    "ChatGPT", "OpenAI", "MachineLearning",
]
OPEN_RATE = 0.30      # 浏览中 30% 的帖子点开看
UPVOTE_RATE = 0.18    # 看过的内容中 18% 上点赞
SESSION_MIN = (10, 22)
LOG_PATH = "/Users/guozhen/matrix-mvp/poc-reddit/browse_log.jsonl"
UDID = "ACMF6R2310005167"


# ---- 工具 ----
def adb(*a):
    subprocess.run(["adb", *a], check=False, capture_output=True)


def log(event):
    event["ts"] = datetime.now().isoformat(timespec="seconds")
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    print(f"   [log] {event.get('event')}: {{ {', '.join(f'{k}={v}' for k,v in event.items() if k not in ('event','ts'))} }}")


def jitter(base, var=0.35):
    t = max(0.3, random.gauss(base, base * var))
    time.sleep(t)
    return t


def setup_driver():
    opts = UiAutomator2Options()
    opts.udid = UDID
    opts.platform_name = "Android"
    opts.automation_name = "UiAutomator2"
    opts.no_reset = True
    opts.set_capability("appium:autoLaunch", False)
    opts.set_capability("appium:skipServerInstallation", True)
    opts.set_capability("appium:skipDeviceInitialization", True)
    opts.new_command_timeout = 600
    return webdriver.Remote("http://127.0.0.1:4723", options=opts)


def restart_reddit():
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "am", "force-stop", "com.reddit.frontpage")
    time.sleep(1)
    adb("shell", "monkey", "-p", "com.reddit.frontpage", "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(5)


# ---- 行为原语 ----
def human_scroll(driver, duration_s):
    """非匀速滚动 + dwell pause"""
    end = time.time() + duration_s
    sw, sh = driver.get_window_size().values()
    while time.time() < end:
        if random.random() < 0.15:
            dy = random.randint(300, 700)
        else:
            dy = random.randint(900, 1500)
        x = random.randint(int(sw * 0.35), int(sw * 0.65))
        y1 = random.randint(int(sh * 0.6), int(sh * 0.82))
        y2 = max(100, y1 - dy)
        driver.swipe(x, y1, x, y2, random.randint(220, 480))
        # dwell - 模拟阅读
        dwell = max(0.5, random.gauss(2.8, 1.4))
        time.sleep(dwell)


def maybe_upvote_on_feed(driver):
    """upvote 在 post_footer 内左侧, 没有独立 id - 按坐标点
    每个 post_unit 的 footer 第一个子 view 内有 ↑ 图标"""
    if random.random() > UPVOTE_RATE:
        return False
    try:
        footers = driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("post_footer")'
        )
        if not footers:
            return False
        # 选屏幕中央的那个 footer (最像用户当前在看的)
        sh = driver.get_window_size()["height"]
        center_y = sh / 2
        target = min(footers, key=lambda f: abs(f.location["y"] + f.size["height"]/2 - center_y))
        # ↑ 图标位置: footer 左侧 + 一点
        loc = target.location
        sz = target.size
        x = loc["x"] + 48   # 左下角 ↑ 图标
        y = loc["y"] + sz["height"] // 2
        driver.tap([(x, y)])
        log({"event": "upvote_feed", "x": x, "y": y})
        jitter(0.8)
        return True
    except Exception as e:
        log({"event": "upvote_err", "err": str(e)[:80]})
        return False


def maybe_open_post(driver):
    if random.random() > OPEN_RATE:
        return False
    try:
        posts = driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("post_unit")'
        )
        # 过滤推广
        promoted = driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("promoted_post_unit")'
        )
        promoted_bounds = {(p.location["y"], p.size["height"]) for p in promoted}
        posts = [p for p in posts if (p.location["y"], p.size["height"]) not in promoted_bounds]
        if not posts:
            return False
        target = random.choice(posts[:3])  # 偏好前几个
        target.click()
        log({"event": "open_post"})
        jitter(2.8)
        # 内部停留 6-22 秒
        dwell_s = random.uniform(6, 22)
        human_scroll(driver, dwell_s)
        # 概率 upvote 详情页
        if random.random() < UPVOTE_RATE * 1.5:  # 进了详情页, 上赞率稍高
            # 详情页里 upvote 可能有独立 id, 先试 resource-id
            tried = False
            for sel in ['new UiSelector().resourceId("upvote_button")',
                        'new UiSelector().descriptionContains("赞")',
                        'new UiSelector().descriptionContains("Upvote")']:
                try:
                    driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel).click()
                    log({"event": "upvote_detail", "via": sel[:40]})
                    tried = True
                    jitter(0.7)
                    break
                except Exception:
                    continue
            if not tried:
                log({"event": "upvote_detail_skip"})
        driver.press_keycode(4)  # BACK
        jitter(1.5)
        return True
    except Exception as e:
        log({"event": "open_post_err", "err": str(e)[:80]})
        return False


def navigate_to_sub(driver, sub):
    """从首页搜 → 进 sub"""
    try:
        driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("main_top_app_bar_search")'
        ).click()
        jitter(1.5)
        # 弹搜索页, 找 EditText
        search = driver.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText")
        search.click()
        jitter(0.6)
        search.send_keys(sub)
        jitter(2.2)
        # 选 r/<sub>
        driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().textContains("r/{sub}")'
        ).click()
        jitter(3.5)
        log({"event": "enter_sub", "sub": sub})
        return True
    except Exception as e:
        log({"event": "nav_err", "sub": sub, "err": str(e)[:80]})
        # 退回首页
        for _ in range(3):
            driver.press_keycode(4)
            jitter(0.6)
        return False


def go_home(driver):
    """回 Reddit 主页 - 强制 force-stop + 冷启, 比 BACK/am-start 稳"""
    adb("shell", "am", "force-stop", "com.reddit.frontpage")
    time.sleep(0.6)
    adb("shell", "monkey", "-p", "com.reddit.frontpage", "-c", "android.intent.category.LAUNCHER", "1")
    jitter(4.5)
    # 验证
    for _ in range(2):
        if driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("main_top_app_bar_search")'
        ):
            log({"event": "home_ok"})
            return
        jitter(1.5)
    log({"event": "home_uncertain"})


def browse_sub(driver, sub, minutes):
    end = time.time() + minutes * 60
    cycle = 0
    while time.time() < end:
        cycle += 1
        scroll_dur = min(random.uniform(8, 22), max(2, end - time.time()))
        log({"event": "scroll", "sub": sub, "cycle": cycle, "dur": round(scroll_dur, 1)})
        human_scroll(driver, scroll_dur)
        if time.time() >= end:
            break
        maybe_upvote_on_feed(driver)
        if time.time() >= end:
            break
        maybe_open_post(driver)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=None, help="覆盖会话时长")
    args = ap.parse_args()

    random.seed()
    session_min = args.minutes if args.minutes else random.uniform(*SESSION_MIN)
    chosen = random.sample(SUBS, random.randint(3, min(5, len(SUBS))))
    per_sub = session_min / len(chosen)
    print(f">>> 会话 ~{session_min:.1f} min, sub 顺序: {chosen}")
    log({"event": "session_start", "planned_min": round(session_min, 1), "subs": chosen})

    restart_reddit()
    driver = setup_driver()
    time.sleep(2)

    for sub in chosen:
        if navigate_to_sub(driver, sub):
            browse_sub(driver, sub, per_sub * random.uniform(0.7, 1.3))
        go_home(driver)

    log({"event": "session_end"})
    print(">>> ✓ 会话结束")
    try:
        driver.quit()
    except Exception:
        pass


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log({"event": "interrupted"})
        sys.exit(130)
    except Exception as e:
        log({"event": "crash", "err": str(e)[:200]})
        import traceback
        traceback.print_exc()
        sys.exit(1)
