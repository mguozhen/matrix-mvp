"""重发到 r/SideProject（独立流程，不依赖 delete 状态）"""
import subprocess
import time
import sys
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

TITLE = "I built an open-source MCP server that turns any Amazon ASIN into a voice-of-customer dashboard"
BODY = "Open-source MCP server for Amazon review analysis. Paste ASIN, get sentiment + pain points + listing improvements. Disclosure: I work with Shulex VOC team. GitHub: mguozhen/voc-amazon-reviews"


def adb(*a):
    subprocess.run(["adb", *a], check=False, capture_output=True)


def shot(driver, name):
    driver.save_screenshot(f"/tmp/rp-{name}.png")


def main():
    print(">>> 唤醒 + 启动 Reddit")
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "am", "force-stop", "com.reddit.frontpage")
    time.sleep(1.5)
    adb("shell", "monkey", "-p", "com.reddit.frontpage", "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(6)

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
    shot(driver, "00-home")

    # 点 + 按钮
    print(">>> 1. 找底部 nav")
    nav_btns = driver.find_elements(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("bottom_nav_button")'
    )
    print(f"   找到 {len(nav_btns)} 个 nav")
    if len(nav_btns) < 2:
        print("   ⚠️ 没找到完整 nav，等 3 秒重试")
        time.sleep(3)
        nav_btns = driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("bottom_nav_button")'
        )
        print(f"   重试找到 {len(nav_btns)} 个")
    nav_btns[1].click()  # + 按钮
    time.sleep(2.5)
    shot(driver, "01-after-plus")

    # 选 [帖子]
    if "post_title_field" not in driver.page_source and "community_selector" not in driver.page_source:
        print(">>> 2. 选 [帖子]")
        for sel in ['new UiSelector().text("帖子")', 'new UiSelector().text("Post")']:
            try:
                driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel).click()
                time.sleep(2.5)
                break
            except Exception:
                continue

    # 选社区
    print(">>> 3. 点社区选择器")
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("community_selector")'
    ).click()
    time.sleep(2)

    # 搜
    print(">>> 4. 搜 SideProject")
    search = driver.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText")
    search.click()
    time.sleep(0.6)
    search.send_keys("SideProject")
    time.sleep(2)

    # 选
    print(">>> 5. 选 r/SideProject")
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("r/SideProject")'
    ).click()
    time.sleep(3)
    shot(driver, "02-form")

    # 填标题 + 正文
    print(">>> 6. 填标题 + 正文")
    edits = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
    print(f"   找到 {len(edits)} 个 EditText")
    if len(edits) < 2:
        print("   ⚠️ EditText 不足")
        driver.quit()
        return
    edits[0].click()
    time.sleep(0.6)
    edits[0].send_keys(TITLE)
    time.sleep(1.5)
    shot(driver, "03-title")
    edits[1].click()
    time.sleep(0.6)
    edits[1].send_keys(BODY)
    time.sleep(2)
    shot(driver, "04-body")

    # 发帖
    print(">>> 7. 点 [发帖]")
    sub = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("action_button")'
    )
    sub.click()
    time.sleep(8)
    shot(driver, "05-submitted")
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
