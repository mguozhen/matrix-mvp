"""Reddit Android App 自动发帖 PoC。

流程：连设备 → 启动 Reddit → 浏览伪装 → 进 r/test → 创建 post → 输标题 → 输正文 → 提交。
"""
import sys
import time

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import config
import human


def get_device_udid():
    """优先用 config，否则取 adb 第一台。"""
    if config.DEVICE_UDID:
        return config.DEVICE_UDID
    import subprocess
    out = subprocess.check_output(["adb", "devices"]).decode()
    for line in out.splitlines()[1:]:
        line = line.strip()
        if line and "\tdevice" in line:
            return line.split("\t")[0]
    raise RuntimeError("没找到 ADB 设备，跑 `adb devices` 确认手机连上了")


def build_driver():
    udid = get_device_udid()
    print(f">>> 使用设备: {udid}")

    opts = UiAutomator2Options()
    opts.udid = udid
    opts.platform_name = "Android"
    opts.automation_name = "UiAutomator2"
    opts.app_package = config.REDDIT_PACKAGE
    opts.app_activity = config.REDDIT_LAUNCH_ACTIVITY
    opts.no_reset = True  # 保留登录态
    opts.new_command_timeout = 300

    return webdriver.Remote(config.APPIUM_URL, options=opts)


def find_one(driver, *selectors, timeout=10):
    """尝试多个选择器，找到第一个返回。selectors 是 (by, value) 元组列表。"""
    end = time.time() + timeout
    while time.time() < end:
        for by, value in selectors:
            try:
                el = driver.find_element(by, value)
                if el.is_displayed():
                    return el
            except Exception:
                pass
        time.sleep(0.5)
    raise TimeoutError(f"找不到元素: {selectors}")


def main():
    driver = build_driver()
    print(">>> Reddit App 已启动，等待加载...")
    human.sleep_human(2.5, 4.0)

    # ── 拟人化：先随机浏览几下 ────────────────────
    print(">>> 模拟浏览（3 次滑动）...")
    human.random_browse(driver, scrolls=3)

    # ── 找搜索按钮，进 r/test ──────────────────
    # Reddit 各版本 UI 略有差异，多备几个选择器
    print(">>> 进入目标 subreddit...")
    search_btn = find_one(
        driver,
        (AppiumBy.ACCESSIBILITY_ID, "Search"),
        (AppiumBy.ID, "com.reddit.frontpage:id/search_view"),
        (AppiumBy.XPATH, "//*[@content-desc='Search']"),
    )
    search_btn.click()
    human.sleep_human()

    search_input = find_one(
        driver,
        (AppiumBy.ID, "com.reddit.frontpage:id/search_view_edit_text"),
        (AppiumBy.CLASS_NAME, "android.widget.EditText"),
    )
    human.type_human(driver, search_input, config.POST_TARGET_SUBREDDIT.lstrip("r/"))
    human.sleep_human(1, 2)

    # 点击第一条 subreddit 结果
    first_result = find_one(
        driver,
        (AppiumBy.XPATH, f"//*[contains(@text, '{config.POST_TARGET_SUBREDDIT}')]"),
        timeout=8,
    )
    first_result.click()
    human.sleep_human(2, 3)

    # ── 找 Create Post 按钮 ──────────────────
    print(">>> 点击 Create Post...")
    create_btn = find_one(
        driver,
        (AppiumBy.ACCESSIBILITY_ID, "Create Post"),
        (AppiumBy.XPATH, "//*[contains(@content-desc, 'Create')]"),
        (AppiumBy.XPATH, "//*[contains(@text, 'Create')]"),
    )
    create_btn.click()
    human.sleep_human(1.5, 3)

    # ── 输标题 ──────────────────
    print(f">>> 输入标题: {config.POST_TITLE}")
    title_input = find_one(
        driver,
        (AppiumBy.ID, "com.reddit.frontpage:id/post_title"),
        (AppiumBy.XPATH, "//*[@text='Title' or contains(@hint, 'Title')]"),
    )
    human.type_human(driver, title_input, config.POST_TITLE)
    human.sleep_human(1, 2)

    # ── 输正文 ──────────────────
    print(">>> 输入正文...")
    body_input = find_one(
        driver,
        (AppiumBy.ID, "com.reddit.frontpage:id/post_body"),
        (AppiumBy.XPATH, "//*[contains(@hint, 'body') or contains(@hint, 'text')]"),
    )
    human.type_human(driver, body_input, config.POST_BODY)
    human.sleep_human(2, 4)  # 发帖前犹豫一下

    # ── 提交 ──────────────────
    print(">>> 点击 Post（提交）...")
    submit_btn = find_one(
        driver,
        (AppiumBy.ID, "com.reddit.frontpage:id/menu_submit"),
        (AppiumBy.XPATH, "//*[@text='Post' or @content-desc='Post']"),
    )
    submit_btn.click()

    print(">>> ✓ 已提交，等待 5 秒确认...")
    time.sleep(5)

    driver.quit()
    print(">>> PoC 完成。去 Reddit App 看看帖子是否发出。")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 失败：{type(e).__name__}: {e}", file=sys.stderr)
        print("\n排错建议：")
        print("  1. 跑 `python3 inspect_ui.py` 导出当前屏幕 UI，确认元素 id")
        print("  2. Reddit App 版本不同 resource-id 可能变化，调整 post.py 的选择器")
        print("  3. 看 Appium server 终端日志，找具体哪步卡住")
        sys.exit(1)
