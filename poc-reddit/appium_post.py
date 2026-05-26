"""Reddit 发帖 PoC v3 · Appium + UiAutomator2

走 Appium，绕过 Reddit Compose 对 ADB input tap 的拦截。
UiAutomator2 通过 AccessibilityService 操作 View 节点，权限更高。

前置：
  1. Appium server 跑在 127.0.0.1:4723
  2. 手机上 Reddit App 已登录、对话框已清理（手动点放弃清"保存草稿"）

跑法:
    python3 appium_post.py
"""
import random
import subprocess
import sys
import time

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ── 配置 ────────────────────────
APPIUM_URL = "http://127.0.0.1:4723"
DEVICE_UDID = "ACMF6R2310005167"   # HONOR ANY-AN00

POST_TARGET = "test"               # r/test
POST_TITLE  = "Testing automation framework"
POST_BODY   = "Hey reddit, just running a quick test to see how this works. Got my coffee ready and figured I would say hi to the community."

DRY_RUN = True  # True = 不点最终"发帖"按钮


def sleep_h(lo=0.5, hi=1.8):
    time.sleep(random.uniform(lo, hi))


def build_driver():
    opts = UiAutomator2Options()
    opts.udid = DEVICE_UDID
    opts.platform_name = "Android"
    opts.automation_name = "UiAutomator2"
    opts.app_package = "com.reddit.frontpage"
    opts.app_activity = "com.reddit.launch.main.MainActivity"
    opts.no_reset = True              # 保留登录态
    opts.dont_stop_app_on_reset = True
    opts.new_command_timeout = 300
    opts.auto_grant_permissions = False
    # 用 Compose UI 支持
    opts.set_capability("appium:disableWindowAnimation", True)
    opts.set_capability("appium:waitForIdleTimeout", 100)

    print(">>> 连接 Appium...")
    return webdriver.Remote(APPIUM_URL, options=opts)


def find_one(driver, *selectors, timeout=15):
    """尝试多个选择器，返回第一个找到的可见元素。"""
    end = time.time() + timeout
    last_err = None
    while time.time() < end:
        for by, value in selectors:
            try:
                el = driver.find_element(by, value)
                if el.is_displayed():
                    return el
            except Exception as e:
                last_err = e
        time.sleep(0.5)
    raise TimeoutError(f"找不到元素 timeout={timeout}s: {selectors[0]}, last_err={last_err}")


def dismiss_save_draft_if_exists(driver):
    """如果有"保存草稿"对话框，点 [放弃] 清掉。"""
    try:
        btn = driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().text("放弃")'
        )
        if btn.is_displayed():
            print(">>> 检测到「保存草稿」对话框，点 [放弃] 清理")
            btn.click()
            sleep_h(1, 2)
    except Exception:
        pass


def screenshot(driver, name):
    path = f"/tmp/appium-{name}.png"
    driver.save_screenshot(path)
    return path


def main():
    driver = build_driver()
    print(">>> Reddit 已启动，等待 3 秒...")
    time.sleep(3)

    dismiss_save_draft_if_exists(driver)
    screenshot(driver, "01-start")

    # ── 1. 点底部 [创建] 按钮（+）──────
    print(">>> 1. 点击底部 [创建/+]")
    create_btn = find_one(
        driver,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("创建")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Create")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("创建")'),
    )
    create_btn.click()
    sleep_h(1.5, 2.5)
    screenshot(driver, "02-create-clicked")

    # 可能弹出"创建" 类型选择菜单（Post / Photo / ...）
    # 找 "创建 Post" 或 "Post"
    try:
        post_option = find_one(
            driver,
            (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("帖子")'),
            (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Post")'),
            timeout=5,
        )
        print(">>> 选择 [创建帖子]")
        post_option.click()
        sleep_h(2, 3)
    except TimeoutError:
        print(">>> 没弹选择菜单，可能直接进了创建页")
    screenshot(driver, "03-create-page")

    # ── 2. 点选择社区 ─────────────────
    print(">>> 2. 点击 [选择社区]")
    community = find_one(
        driver,
        (AppiumBy.ID, "community_selector"),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("选择社区")'),
    )
    community.click()
    sleep_h(1.5, 2.5)
    screenshot(driver, "04-community-picker")

    # ── 3. 点搜索框并输入 ──────────────
    print(">>> 3. 找搜索框输入")
    search_input = find_one(
        driver,
        (AppiumBy.CLASS_NAME, "android.widget.EditText"),
    )
    search_input.click()
    sleep_h(0.5, 1)
    print(f">>> 输入 sub: {POST_TARGET}")
    # send_keys 是 IME 注入，不走 input 命令
    search_input.send_keys(POST_TARGET)
    sleep_h(1.5, 2.5)
    screenshot(driver, "05-after-search")

    # ── 4. 点击 r/test 结果 ──────────
    print(f">>> 4. 点击 r/{POST_TARGET} 结果")
    sub_result = find_one(
        driver,
        (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("r/{POST_TARGET}")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("r/{POST_TARGET}")'),
        timeout=8,
    )
    sub_result.click()
    sleep_h(2, 3)
    screenshot(driver, "06-sub-picked")

    # ── 5. 点标题并输入 ─────────────
    print(">>> 5. 点 [标题] 输入")
    title = find_one(
        driver,
        (AppiumBy.ID, "post_title_field"),
    )
    title.click()
    sleep_h(0.5, 1)
    title.send_keys(POST_TITLE)
    sleep_h(1, 2)
    screenshot(driver, "07-title-typed")

    # ── 6. 点正文并输入 ─────────────
    print(">>> 6. 点 [正文] 输入")
    body = find_one(
        driver,
        (AppiumBy.ID, "post_body_field"),
    )
    body.click()
    sleep_h(0.5, 1)
    body.send_keys(POST_BODY)
    sleep_h(2.5, 4)
    screenshot(driver, "08-body-typed")

    # ── 7. 提交 ────────────────────
    if DRY_RUN:
        print(">>> ⚠️ DRY-RUN，不点 [发帖]。看 /tmp/appium-08-body-typed.png")
    else:
        print(">>> 7. 点击 [发帖]")
        submit = find_one(
            driver,
            (AppiumBy.ID, "action_button"),
            (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("发帖")'),
        )
        submit.click()
        sleep_h(3, 5)
        screenshot(driver, "09-submitted")

    print(">>> ✓ 完成。截图：/tmp/appium-*.png")
    driver.quit()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ {type(e).__name__}: {e}", file=sys.stderr)
        print("\n排错：")
        print("  1. 看 /tmp/appium.log（Appium server 日志）")
        print("  2. 看 /tmp/appium-*.png 截图")
        sys.exit(1)
