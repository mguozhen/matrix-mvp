"""最小验证：Appium 能否在 Reddit Compose UI 上 click + send_keys

前置：用户手动打开 Reddit → 点 + → 创建 Post，停在"选择社区/标题/正文"页

跑法:
    python3 appium_minimal.py
"""
import time
import sys
import random

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

DEVICE_UDID = "ACMF6R2310005167"


def main():
    opts = UiAutomator2Options()
    opts.udid = DEVICE_UDID
    opts.platform_name = "Android"
    opts.automation_name = "UiAutomator2"
    opts.no_reset = True
    # 不指定 app_package/activity，让 Appium 在当前 Activity 上挂载
    opts.set_capability("appium:autoLaunch", False)
    opts.set_capability("appium:skipServerInstallation", True)
    opts.new_command_timeout = 300

    print(">>> 连接 Appium（不启动 App，挂在当前界面）...")
    driver = webdriver.Remote("http://127.0.0.1:4723", options=opts)
    time.sleep(2)

    # 截图当前界面
    driver.save_screenshot("/tmp/appium-min-00.png")
    print(">>> 截图：/tmp/appium-min-00.png")

    # 检查当前是否在创建页
    page = driver.page_source
    if "post_title_field" not in page:
        if "保存草稿" in page:
            print(">>> 检测到「保存草稿」对话框，先点 [放弃]")
            btn = driver.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().text("放弃")',
            )
            btn.click()
            time.sleep(2)
            driver.save_screenshot("/tmp/appium-min-01-dismissed.png")
            print(">>> ✓ 对话框已关闭。请手动重新进入创建页，然后重跑")
            driver.quit()
            return

        print(">>> ❌ 不在创建页。请：手机 Reddit App → 底部 + → 创建 Post → 重跑")
        driver.quit()
        sys.exit(1)

    print(">>> ✓ 检测到在创建页")
    driver.save_screenshot("/tmp/appium-min-02-create.png")

    # ── 测试 1：点标题输入框 ─────────
    print(">>> Test 1: 点击 [标题] 输入框")
    title_el = driver.find_element(AppiumBy.ID, "post_title_field")
    print(f"   元素已找到: {title_el.size}, displayed={title_el.is_displayed()}")
    title_el.click()
    time.sleep(1)
    driver.save_screenshot("/tmp/appium-min-03-title-clicked.png")

    # ── 测试 2：输入标题 ─────────────
    test_title = "Appium PoC test"
    print(f">>> Test 2: send_keys('{test_title}')")
    title_el.send_keys(test_title)
    time.sleep(1.5)
    driver.save_screenshot("/tmp/appium-min-04-title-typed.png")

    # ── 测试 3：点正文 + 输入 ─────────
    print(">>> Test 3: 点 [正文] + 输入")
    body_el = driver.find_element(AppiumBy.ID, "post_body_field")
    body_el.click()
    time.sleep(0.8)
    body_el.send_keys("Hello from Appium. Testing if this framework can drive Reddit Compose UI.")
    time.sleep(2)
    driver.save_screenshot("/tmp/appium-min-05-body-typed.png")

    print(">>> ✓ 所有操作完成。看截图 /tmp/appium-min-*.png")
    print(">>> 验证：04-title-typed.png 标题框里有 'Appium PoC test'？")
    print(">>> 验证：05-body-typed.png 正文里有英文段落？")

    driver.quit()


if __name__ == "__main__":
    main()
