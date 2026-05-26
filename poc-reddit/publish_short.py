"""一气呵成发帖 · 极短正文 + 关键步骤"""
import random
import subprocess
import time
import sys

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

TITLE = "I built an open-source MCP server that turns any Amazon ASIN into a voice-of-customer dashboard"
BODY = "Hey r/SideProject. Made an open-source MCP server (MIT) that runs voice-of-customer analysis on any Amazon ASIN via Shulex API. Paste ASIN, get sentiment, pain points, listing improvement suggestions. Disclosure: I work with Shulex VOC team. GitHub: mguozhen/voc-amazon-reviews. Feedback welcome."


def adb(*a):
    subprocess.run(["adb", *a], check=False, capture_output=True)


def main():
    print(">>> 重启 Reddit")
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "am", "force-stop", "com.reddit.frontpage")
    time.sleep(2)
    adb("shell", "monkey", "-p", "com.reddit.frontpage", "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(5)

    opts = UiAutomator2Options()
    opts.udid = "ACMF6R2310005167"
    opts.platform_name = "Android"
    opts.automation_name = "UiAutomator2"
    opts.no_reset = True
    opts.set_capability("appium:autoLaunch", False)
    opts.set_capability("appium:skipServerInstallation", True)
    opts.set_capability("appium:skipDeviceInitialization", True)
    opts.new_command_timeout = 600

    driver = webdriver.Remote("http://127.0.0.1:4723", options=opts)
    time.sleep(2)

    # 1. 底部 + 按钮
    print(">>> 1. 点 +")
    nav_btns = driver.find_elements(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("bottom_nav_button")'
    )
    nav_btns[1].click()
    time.sleep(2.5)

    # 2. 弹类型菜单 → 选"帖子"
    if "post_title_field" not in driver.page_source:
        try:
            print(">>> 2. 选 [帖子]")
            driver.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().text("帖子")'
            ).click()
            time.sleep(2.5)
        except Exception:
            pass

    # 3. 选社区
    print(">>> 3. 选社区")
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("community_selector")'
    ).click()
    time.sleep(2)

    # 4. 输入 sub
    print(">>> 4. 搜 SideProject")
    search = driver.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText")
    search.click()
    time.sleep(0.7)
    search.send_keys("SideProject")
    time.sleep(2)

    # 5. 点 r/SideProject
    print(">>> 5. 选 r/SideProject")
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("r/SideProject")'
    ).click()
    time.sleep(3)

    # 6. 标题
    print(">>> 6. 标题")
    t = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("post_title_field")'
    )
    t.click()
    time.sleep(0.7)
    t.send_keys(TITLE)
    time.sleep(1.5)
    driver.save_screenshot("/tmp/ps-title.png")

    # 7. 正文（短，一次性）
    print(">>> 7. 正文")
    b = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("post_body_field")'
    )
    b.click()
    time.sleep(0.7)
    b.send_keys(BODY)
    time.sleep(2.5)
    driver.save_screenshot("/tmp/ps-body.png")

    # 8. 发帖
    print(">>> 8. 发帖")
    sub = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("action_button")'
    )
    sub.click()
    time.sleep(7)
    driver.save_screenshot("/tmp/ps-done.png")
    print(">>> ✓ 完成")
    try:
        driver.quit()
    except Exception:
        pass


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ {type(e).__name__}: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
