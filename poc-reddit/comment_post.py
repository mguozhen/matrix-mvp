"""comment_post.py - 在指定 Reddit URL 下发评论

用法:
    python3 comment_post.py --url https://www.reddit.com/r/sideproject/comments/xxxxx/ \\
                            --text "Your comment text here."

策略:
- am start -a VIEW -d URL 让 Reddit app 深链打开帖子
- 找 post_comment_button 点开评论编辑器
- 找 EditText 输入文字
- 点 [发布] / [Post]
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


def shot(driver, name):
    driver.save_screenshot(f"/tmp/cp-{name}.png")


def deep_open(url):
    """通过 deeplink 打开帖子"""
    print(f">>> 深链打开: {url}")
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    time.sleep(0.5)
    adb("shell", "am", "start", "-a", "android.intent.action.VIEW",
        "-d", url, "com.reddit.frontpage")
    time.sleep(7)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--dry-run", action="store_true", help="只打开,不发")
    args = ap.parse_args()

    deep_open(args.url)
    driver = setup_driver()
    time.sleep(2)
    shot(driver, "00-opened")

    # 1. 找 post_comment_button (帖子卡片底部的评论按钮)
    print(">>> 1. 点 post_comment_button 打开评论编辑器")
    try:
        btns = driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("post_comment_button")'
        )
        print(f"   找到 {len(btns)} 个 post_comment_button")
        if not btns:
            # 备用: 找包含 "添加评论" / "Add a comment" 文本的元素
            for sel in ['new UiSelector().textContains("添加评论")',
                        'new UiSelector().textContains("Add a comment")',
                        'new UiSelector().textContains("回复")']:
                els = driver.find_elements(AppiumBy.ANDROID_UIAUTOMATOR, sel)
                if els:
                    els[0].click()
                    print(f"   备用 selector 成功: {sel}")
                    break
            else:
                print("   ❌ 找不到评论入口")
                shot(driver, "01-no-entry")
                driver.quit()
                sys.exit(1)
        else:
            btns[0].click()
        time.sleep(3)
    except Exception as e:
        print(f"   ❌ {e}")
        shot(driver, "01-err")
        driver.quit()
        sys.exit(1)
    shot(driver, "02-editor")

    # 2. 找 EditText 输入评论
    print(">>> 2. 找 EditText 输入")
    edits = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
    print(f"   找到 {len(edits)} 个 EditText")
    if not edits:
        print("   ❌ 没找到输入框")
        shot(driver, "03-no-edit")
        driver.quit()
        sys.exit(1)
    target = edits[-1]  # 通常最后一个是评论输入框
    target.click()
    time.sleep(0.8)
    target.send_keys(args.text)
    time.sleep(2.5)
    shot(driver, "04-typed")

    # 3. 找发布按钮
    if args.dry_run:
        print(">>> [DRY RUN] 不点发布")
        driver.quit()
        return

    print(">>> 3. 点发布")
    posted = False
    for sel in [
        'new UiSelector().resourceId("action_button")',
        'new UiSelector().text("发布")',
        'new UiSelector().text("发帖")',
        'new UiSelector().text("Post")',
        'new UiSelector().text("回复")',
        'new UiSelector().text("Reply")',
        'new UiSelector().descriptionContains("Post")',
        'new UiSelector().descriptionContains("发布")',
    ]:
        try:
            el = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
            el.click()
            print(f"   ✓ 点了: {sel[:60]}")
            posted = True
            break
        except Exception:
            continue
    if not posted:
        print("   ❌ 没找到发布按钮")
        shot(driver, "05-no-post-btn")
        driver.quit()
        sys.exit(1)

    time.sleep(6)
    shot(driver, "06-submitted")
    print(">>> ✓ 完成")
    try:
        driver.quit()
    except Exception:
        pass


if __name__ == "__main__":
    main()
