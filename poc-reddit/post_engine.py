"""post_engine.py - 发帖到指定 sub

用法:
    python3 post_engine.py --sub SideProject --title "标题" --body "正文"
"""
import argparse
import subprocess
import sys
import time

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

UDID = "ACMF6R2310005167"


def adb(*a):
    subprocess.run(["adb", *a], check=False, capture_output=True)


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


def shot(driver, n):
    driver.save_screenshot(f"/tmp/pe-{n}.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", required=True, help="目标 sub (不带 r/)")
    ap.add_argument("--title", required=True)
    ap.add_argument("--body", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    print(f">>> 发帖目标: r/{args.sub}")
    print(f"   标题: {args.title[:80]}")
    print(f"   正文: {len(args.body)} 字符")

    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "am", "force-stop", "com.reddit.frontpage")
    time.sleep(1.5)
    adb("shell", "monkey", "-p", "com.reddit.frontpage", "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(6)

    driver = setup_driver()
    time.sleep(2)
    shot(driver, "00")

    # 1. 底部 + 按钮
    print(">>> 1. 点 +")
    nav_btns = driver.find_elements(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("bottom_nav_button")'
    )
    if len(nav_btns) < 2:
        print("   ❌ bottom_nav 不全")
        driver.quit()
        sys.exit(1)
    nav_btns[1].click()
    time.sleep(2.5)

    # 2. 选 "帖子"
    if "post_title_field" not in driver.page_source and "community_selector" not in driver.page_source:
        for sel in ['new UiSelector().text("帖子")', 'new UiSelector().text("Post")']:
            try:
                driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel).click()
                time.sleep(2.5)
                break
            except Exception:
                continue

    # 3. 选社区
    print(">>> 2. 选社区")
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("community_selector")'
    ).click()
    time.sleep(2)

    # 4. 搜
    search = driver.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText")
    search.click()
    time.sleep(0.7)
    search.send_keys(args.sub)
    time.sleep(2)

    # 5. 选
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        f'new UiSelector().text("r/{args.sub}")'
    ).click()
    time.sleep(3)
    shot(driver, "01-form")

    # 6. 标题 + 正文
    print(">>> 3. 填标题 + 正文")
    edits = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
    if len(edits) < 2:
        print(f"   ❌ EditText 不足 ({len(edits)})")
        driver.quit()
        sys.exit(1)
    edits[0].click()
    time.sleep(0.6)
    edits[0].send_keys(args.title)
    time.sleep(1.2)
    edits[1].click()
    time.sleep(0.6)
    edits[1].send_keys(args.body)
    time.sleep(2)
    shot(driver, "02-filled")

    if args.dry_run:
        print(">>> [DRY RUN] 不发")
        driver.quit()
        return

    # 7. 发
    print(">>> 4. 点 [发帖]")
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("action_button")'
    ).click()
    time.sleep(8)
    shot(driver, "03-submitted")
    print(">>> ✓ 完成")
    try:
        driver.quit()
    except Exception:
        pass


if __name__ == "__main__":
    main()
