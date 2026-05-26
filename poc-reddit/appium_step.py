"""Appium 分步推进：从 Reddit Feed 主页 → 创建页

用 Appium 的能力替代 ADB input tap（已知 ADB input tap 对 Reddit Compose 不工作）。
"""
import time
import sys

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
    opts.set_capability("appium:autoLaunch", False)
    opts.set_capability("appium:skipServerInstallation", True)
    opts.set_capability("appium:skipDeviceInitialization", True)   # 跳过装 Settings
    opts.set_capability("appium:noReset", True)
    opts.set_capability("appium:fullReset", False)
    opts.set_capability("appium:uiautomator2ServerInstallTimeout", 120000)
    opts.new_command_timeout = 300

    print(">>> 连接 Appium...")
    driver = webdriver.Remote("http://127.0.0.1:4723", options=opts)
    time.sleep(2)
    driver.save_screenshot("/tmp/appium-step-00.png")

    # ── 1. 点底部 + 按钮 ──────────
    print(">>> 1. 找底部 [创建/+] 按钮")
    # 尝试多种选择器
    selectors = [
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("创建").clickable(true)'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Create").clickable(true)'),
        # 用坐标 fallback：底部第二个按钮
    ]
    el = None
    for by, value in selectors:
        try:
            el = driver.find_element(by, value)
            if el.is_displayed():
                print(f"   命中: {value}")
                break
        except Exception:
            el = None

    if not el:
        # 实在不行用坐标点：屏幕宽 1080，5 按钮等分位约 (108, 252, 396, 540, 684)→4按钮等分：(135, 405, 675, 945)
        # 看截图底部 nav，4 按钮中 + 在第二个位置
        print(">>> 没找到，用坐标 (270, 2290) 点击")
        driver.tap([(270, 2290)])
    else:
        el.click()

    time.sleep(2.5)
    driver.save_screenshot("/tmp/appium-step-01-clicked-create.png")

    # ── 2. 看弹出了什么 ────────────
    page = driver.page_source
    print(">>> 弹出后界面分析:")
    print(f"   包含 'community_selector': {'community_selector' in page}")
    print(f"   包含 'post_title_field': {'post_title_field' in page}")
    print(f"   包含 '帖子/Post': {'帖子' in page or 'Post' in page}")
    print(f"   包含 '保存草稿': {'保存草稿' in page}")

    # 如果是"创建" 菜单弹出（有 Post / Image / Video 类型），点 Post
    if "post_title_field" not in page:
        print(">>> 2. 找 [Post / 帖子] 选项")
        for by, val in [
            (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("帖子")'),
            (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Post")'),
        ]:
            try:
                btn = driver.find_element(by, val)
                if btn.is_displayed():
                    print(f"   命中: {val}")
                    btn.click()
                    time.sleep(2)
                    break
            except Exception:
                pass
        driver.save_screenshot("/tmp/appium-step-02-after-post.png")

    # ── 3. 应该到创建页了 ──────────
    page = driver.page_source
    if "post_title_field" in page:
        print(">>> ✓ 到达创建页！")

        # 填标题 —— 用 UiSelector resourceId（Compose 的 resource-id 没 package 前缀）
        print(">>> 3. 点标题 + 输入")
        title = driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("post_title_field")'
        )
        title.click()
        time.sleep(0.8)
        title.send_keys("Appium PoC test")
        time.sleep(1.5)
        driver.save_screenshot("/tmp/appium-step-03-title.png")

        # 填正文
        print(">>> 4. 点正文 + 输入")
        body = driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("post_body_field")'
        )
        body.click()
        time.sleep(0.8)
        body.send_keys("Hello reddit, testing Appium framework on a HONOR X30.")
        time.sleep(2)
        driver.save_screenshot("/tmp/appium-step-04-body.png")

        print(">>> ✓ 完成。DRY-RUN：不点发帖。看截图验证标题/正文是否填进去")
    else:
        print(">>> ❌ 没到创建页，看 /tmp/appium-step-02-after-post.png")

    driver.quit()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        print(f"\n❌ {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
