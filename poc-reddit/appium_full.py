"""完整 Appium PoC：从 Reddit Feed → 创建 Post → 选 r/test → 填标题正文 → 提交

跑前请确保：
1. Appium server 在 127.0.0.1:4723
2. 3 个 Appium APK 已装到手机（io.appium.settings 等）

跑法:
    export ANDROID_HOME=/opt/homebrew/share/android-commandlinetools
    python3 appium_full.py
"""
import random
import subprocess
import time
import sys

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

DEVICE_UDID = "ACMF6R2310005167"
APPIUM_URL = "http://127.0.0.1:4723"

POST_TARGET   = "test"
POST_TITLE    = "Appium PoC: r/test post"
POST_BODY     = "Hey reddit, just testing automation framework on a HONOR phone. Got coffee, said hi."

DRY_RUN = True   # True = 不点最终 [发帖]


def adb(*args):
    subprocess.run(["adb", *args], check=False, capture_output=True)


def sleep_h(lo=0.6, hi=2.0):
    time.sleep(random.uniform(lo, hi))


def reset_reddit():
    """强制结束 Reddit + 重启，回到主页"""
    print(">>> 重置 Reddit App...")
    adb("shell", "am", "force-stop", "com.reddit.frontpage")
    time.sleep(2)
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "monkey", "-p", "com.reddit.frontpage", "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(5)


def build_driver():
    opts = UiAutomator2Options()
    opts.udid = DEVICE_UDID
    opts.platform_name = "Android"
    opts.automation_name = "UiAutomator2"
    opts.no_reset = True
    opts.set_capability("appium:autoLaunch", False)
    opts.set_capability("appium:skipServerInstallation", True)
    opts.set_capability("appium:skipDeviceInitialization", True)
    opts.set_capability("appium:uiautomator2ServerInstallTimeout", 120000)
    opts.new_command_timeout = 300
    return webdriver.Remote(APPIUM_URL, options=opts)


def find_by_rid(driver, rid: str, timeout=15):
    """Compose UI 用 UiSelector resourceId 找元素"""
    end = time.time() + timeout
    last = None
    while time.time() < end:
        try:
            el = driver.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().resourceId("{rid}")'
            )
            if el.is_displayed():
                return el
        except Exception as e:
            last = e
        time.sleep(0.4)
    raise TimeoutError(f"找不到 resource-id={rid!r}: {last}")


def find_by_text(driver, text: str, timeout=10, exact=False):
    end = time.time() + timeout
    selector = f'new UiSelector().text("{text}")' if exact else f'new UiSelector().textContains("{text}")'
    last = None
    while time.time() < end:
        try:
            el = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, selector)
            if el.is_displayed():
                return el
        except Exception as e:
            last = e
        time.sleep(0.4)
    raise TimeoutError(f"找不到 text={text!r}: {last}")


def shot(driver, name):
    driver.save_screenshot(f"/tmp/poc-{name}.png")


def main():
    reset_reddit()

    print(">>> 连接 Appium...")
    driver = build_driver()
    time.sleep(2)
    shot(driver, "00-home")

    # ── 1. 点底部 [+] 创建按钮 ─────────
    print(">>> 1. 点底部 [+] 按钮（屏幕宽 1080，底部 4 按钮，+ 在 x=270）")
    sleep_h()
    driver.tap([(270, 2290)])
    sleep_h(2.0, 3.0)
    shot(driver, "01-after-plus")

    # 创建页 or 类型选择菜单？
    page = driver.page_source
    if "post_title_field" not in page and "community_selector" not in page:
        # 弹出了类型菜单，需要选 [帖子/Post]
        print(">>> 1.5 弹出类型菜单，选 [帖子]")
        try:
            t = find_by_text(driver, "帖子", timeout=4)
            t.click()
            sleep_h(2, 3)
        except TimeoutError:
            try:
                t = find_by_text(driver, "Post", timeout=4)
                t.click()
                sleep_h(2, 3)
            except TimeoutError:
                pass
        shot(driver, "02-after-post-type")

    # ── 2. 点 [选择社区] ─────────────
    print(">>> 2. 点 [选择社区]")
    sleep_h()
    selector = find_by_rid(driver, "community_selector")
    selector.click()
    sleep_h(1.8, 2.8)
    shot(driver, "03-community-picker")

    # ── 3. 找搜索框输入 ────────────
    print(">>> 3. 找搜索框输入 sub 名")
    # 搜索框是顶部 EditText
    search_box = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.EditText")'
    )
    search_box.click()
    sleep_h(0.5, 1.0)
    search_box.send_keys(POST_TARGET)
    sleep_h(1.5, 2.5)
    shot(driver, "04-searched")

    # ── 4. 点击 r/test 结果 ──────
    print(f">>> 4. 点击 r/{POST_TARGET}")
    # 精确匹配 r/test（避免命中 r/testing 之类）
    sub_result = find_by_text(driver, f"r/{POST_TARGET}", exact=True, timeout=8)
    sub_result.click()
    sleep_h(2, 3)
    shot(driver, "05-after-pick-sub")

    # ── 5. 填标题 ──────────────────
    print(f">>> 5. 填标题: {POST_TITLE}")
    title = find_by_rid(driver, "post_title_field")
    title.click()
    sleep_h(0.4, 0.9)
    title.send_keys(POST_TITLE)
    sleep_h(1, 2)
    shot(driver, "06-title")

    # ── 6. 填正文 ──────────────────
    print(">>> 6. 填正文")
    body = find_by_rid(driver, "post_body_field")
    body.click()
    sleep_h(0.4, 0.9)
    body.send_keys(POST_BODY)
    sleep_h(2.5, 4.0)  # 发帖前犹豫
    shot(driver, "07-body")

    # ── 7. 点 [发帖] ─────────────
    if DRY_RUN:
        print(">>> ⚠️ DRY-RUN：不点 [发帖]。看 /tmp/poc-07-body.png")
    else:
        print(">>> 7. 点 [发帖]")
        try:
            submit = find_by_rid(driver, "action_button", timeout=8)
        except TimeoutError:
            submit = find_by_text(driver, "发帖", exact=True, timeout=5)
        submit.click()
        sleep_h(4, 7)
        shot(driver, "08-submitted")
        print(">>> ✓ 已提交，去 Reddit 看帖子吧")

    driver.quit()
    print(">>> 完成。截图：/tmp/poc-*.png")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        print(f"\n❌ {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
