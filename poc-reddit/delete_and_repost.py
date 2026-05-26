"""删除刚发的 r/SideProject 帖子 → 重新发一遍"""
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
    driver.save_screenshot(f"/tmp/dr-{name}.png")


def main():
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    time.sleep(1)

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
    shot(driver, "00-start")

    # ==================== 删除阶段 ====================
    # 1. 底部导航 → 个人主页（最右一个 nav button）
    print(">>> 1. 进个人主页")
    nav_btns = driver.find_elements(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("bottom_nav_button")'
    )
    print(f"   找到 {len(nav_btns)} 个 nav 按钮")
    nav_btns[-1].click()  # 最后一个 = 头像
    time.sleep(3)
    shot(driver, "01-profile-tap")

    shot(driver, "02-profile")

    # 3. 直接在个人 feed 上找 post_overflow（⋮）
    print(">>> 3. 找帖子卡片上的 post_overflow")
    overflows = driver.find_elements(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("post_overflow")'
    )
    print(f"   找到 {len(overflows)} 个 post_overflow")
    if not overflows:
        print("   ❌ feed 上没看到 ⋮，退出")
        shot(driver, "03-no-overflow")
        driver.quit()
        return
    overflows[0].click()
    time.sleep(2)
    shot(driver, "05-menu")

    # 5. 点 "删除"
    print(">>> 5. 点 删除")
    delete_sels = [
        'new UiSelector().text("删除")',
        'new UiSelector().text("Delete")',
        'new UiSelector().textContains("删除")',
    ]
    deleted = False
    for sel in delete_sels:
        try:
            driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel).click()
            deleted = True
            print(f"   ✓ 点了删除: {sel}")
            time.sleep(2)
            break
        except Exception:
            continue
    if not deleted:
        print("   ❌ 没找到删除按钮")
        driver.quit()
        return
    shot(driver, "06-confirm-dialog")

    # 6. 确认对话框
    print(">>> 6. 确认删除")
    confirm_sels = [
        'new UiSelector().text("删除")',
        'new UiSelector().text("Delete")',
        'new UiSelector().text("确认")',
        'new UiSelector().text("是")',
        'new UiSelector().text("Yes")',
    ]
    for sel in confirm_sels:
        try:
            els = driver.find_elements(AppiumBy.ANDROID_UIAUTOMATOR, sel)
            if els:
                els[-1].click()  # 对话框里最后一个 "删除" 通常是确认
                print(f"   ✓ 确认: {sel}")
                time.sleep(3)
                break
        except Exception:
            continue
    shot(driver, "07-after-delete")
    print(">>> ✓ 删除完成")

    # ==================== 重发阶段 ====================
    print("\n\n>>> ============ 开始重新发帖 ============")

    # 回到首页
    print(">>> R1. 回首页（连按 BACK）")
    for _ in range(4):
        driver.press_keycode(4)
        time.sleep(1)
    time.sleep(2)
    shot(driver, "10-back-home")

    # 底部 + 按钮
    print(">>> R2. 点 +")
    nav_btns = driver.find_elements(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("bottom_nav_button")'
    )
    nav_btns[1].click()
    time.sleep(2.5)
    shot(driver, "11-after-plus")

    # 如果有类型菜单，选"帖子"
    if "post_title_field" not in driver.page_source:
        try:
            print(">>> R3. 选 [帖子]")
            driver.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().text("帖子")'
            ).click()
            time.sleep(2.5)
        except Exception:
            try:
                driver.find_element(
                    AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().text("Post")'
                ).click()
                time.sleep(2.5)
            except Exception:
                pass

    # 选社区
    print(">>> R4. 选社区")
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("community_selector")'
    ).click()
    time.sleep(2)

    # 搜 sub
    print(">>> R5. 搜 SideProject")
    search = driver.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText")
    search.click()
    time.sleep(0.7)
    search.send_keys("SideProject")
    time.sleep(2)

    # 选 r/SideProject
    print(">>> R6. 选 r/SideProject")
    driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("r/SideProject")'
    ).click()
    time.sleep(3)
    shot(driver, "12-form")

    # 标题（用 EditText 数组方式，更稳）
    print(">>> R7. 填标题 + 正文")
    edits = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
    print(f"   找到 {len(edits)} 个 EditText")
    if len(edits) >= 2:
        edits[0].click()
        time.sleep(0.6)
        edits[0].send_keys(TITLE)
        time.sleep(1.5)
        edits[1].click()
        time.sleep(0.6)
        edits[1].send_keys(BODY)
        time.sleep(2)
    else:
        print("   ⚠️ EditText 不足 2 个")
    shot(driver, "13-filled")

    # 发帖
    print(">>> R8. 点 [发帖]")
    sub = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("action_button")'
    )
    sub.click()
    time.sleep(7)
    shot(driver, "14-submitted")
    print(">>> ✓ 重新发帖完成")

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
