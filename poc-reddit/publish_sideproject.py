"""发推广帖到 r/SideProject

目标 sub: SideProject
标题: A (推荐版)
正文: 软推 + disclosure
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

TARGET_SUB = "SideProject"
TITLE = "I built an open-source MCP server that turns any Amazon ASIN into a voice-of-customer dashboard"

BODY = """Hi r/SideProject,

I've been hacking on Review Analyzer for the past few weeks — an open-source MCP server that lets any AI agent (Claude / Cursor / Cline) run voice-of-customer analysis on Amazon products in one prompt.

Disclosure first: I work with the Shulex VOC team — Shulex's OpenAPI is what powers the review-fetching layer. The tool is MIT-licensed and free, but I want to be upfront about the connection.

What it does:
Inputs: an ASIN (auto-fetches from 10 markets, free 100 calls/month) or any reviews CSV (Helium 10 export, eBay, Shopify, custom — fuzzy column detection)
Outputs: markdown report, structured JSON, and a black-gold HTML dashboard with sentiment + pain points + listing improvement suggestions

Why I built it:
I kept asking Claude things like summarize the complaints in B08N5WRWNW reviews and got hallucinations. I wanted real data, agent-callable as MCP tool, and copy-ready output I can paste into Seller Central.

Stack:
Python + uvx (one-line install)
6 MCP tools
Optional Anthropic API for the listing-improvement step
MIT license, runs locally or on Smithery cloud

GitHub: github.com/mguozhen/voc-amazon-reviews

I'd love feedback — especially on other review sources, pain-point taxonomies, and MCP integration weirdness with your favorite agent.

Happy to answer anything."""

DRY_RUN = False  # 真发


def adb(*args):
    subprocess.run(["adb", *args], check=False, capture_output=True)


def sleep_h(lo=0.6, hi=2.0):
    time.sleep(random.uniform(lo, hi))


def reset_reddit():
    print(">>> 重置 Reddit App...")
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "am", "force-stop", "com.reddit.frontpage")
    time.sleep(2)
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
    opts.new_command_timeout = 300
    return webdriver.Remote(APPIUM_URL, options=opts)


def find_rid(driver, rid, timeout=15):
    end = time.time() + timeout
    while time.time() < end:
        try:
            el = driver.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().resourceId("{rid}")'
            )
            if el.is_displayed():
                return el
        except Exception:
            pass
        time.sleep(0.4)
    raise TimeoutError(f"not found resourceId={rid}")


def find_text(driver, text, exact=False, timeout=10):
    end = time.time() + timeout
    sel = f'new UiSelector().text("{text}")' if exact else f'new UiSelector().textContains("{text}")'
    while time.time() < end:
        try:
            el = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
            if el.is_displayed():
                return el
        except Exception:
            pass
        time.sleep(0.4)
    raise TimeoutError(f"not found text={text}")


def shot(driver, name):
    driver.save_screenshot(f"/tmp/pub-{name}.png")


def main():
    reset_reddit()
    driver = build_driver()
    time.sleep(2)
    shot(driver, "00")

    # 1. 点底部 + 按钮 —— 用 UiSelector 而非坐标（避免被 ads 卡覆盖）
    print(">>> 1. 点底部 [+] 按钮（用 UiSelector 找 nav）")
    # 底部 nav 是 5 个 bottom_nav_button，第 2 个是 +
    nav_btns = driver.find_elements(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("bottom_nav_button")'
    )
    print(f"   找到 {len(nav_btns)} 个底部 nav 按钮")
    if len(nav_btns) >= 2:
        # 检查每个按钮 + content-desc 找 "创建"
        plus_btn = None
        for i, btn in enumerate(nav_btns):
            cd = btn.get_attribute("content-desc") or ""
            print(f"   #{i}: desc={cd!r}, loc={btn.location}")
            if "创建" in cd or "Create" in cd or "post" in cd.lower():
                plus_btn = btn
                break
        if not plus_btn and len(nav_btns) >= 2:
            # 找不到 desc 用第 2 个 (index 1)
            plus_btn = nav_btns[1]
            print(f"   兜底选 nav_btns[1]")
        plus_btn.click()
    else:
        # 兜底坐标
        driver.tap([(270, 2290)])
    sleep_h(2.0, 3.0)
    shot(driver, "01")

    # 看是否弹出类型菜单
    page = driver.page_source
    if "post_title_field" not in page and "community_selector" not in page:
        print(">>> 1.5 选择 [帖子] 类型")
        try:
            find_text(driver, "帖子", timeout=4).click()
        except TimeoutError:
            try:
                find_text(driver, "Post", timeout=4).click()
            except TimeoutError:
                pass
        sleep_h(2, 3)
        shot(driver, "02")

    # 2. 点选择社区
    print(">>> 2. 点 [选择社区]")
    find_rid(driver, "community_selector").click()
    sleep_h(1.5, 2.5)
    shot(driver, "03")

    # 3. 输入 sub
    print(f">>> 3. 搜索 sub: {TARGET_SUB}")
    search_box = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.EditText")'
    )
    search_box.click()
    sleep_h(0.5, 1.0)
    search_box.send_keys(TARGET_SUB)
    sleep_h(1.5, 2.5)
    shot(driver, "04")

    # 4. 点 r/SideProject（精确匹配，避免命中其他）
    print(">>> 4. 点 r/SideProject")
    sub_text = f"r/{TARGET_SUB}"
    try:
        find_text(driver, sub_text, exact=True, timeout=6).click()
    except TimeoutError:
        # 兜底：包含匹配
        find_text(driver, sub_text, exact=False, timeout=4).click()
    sleep_h(2.5, 3.5)
    shot(driver, "05")

    # 5. 标题
    print(">>> 5. 填标题")
    title = find_rid(driver, "post_title_field")
    title.click()
    sleep_h(0.5, 1.0)
    title.send_keys(TITLE)
    sleep_h(1.5, 2.5)
    shot(driver, "06")

    # 6. 正文（长，慢慢输）
    print(">>> 6. 填正文（这一步会比较慢...）")
    body = find_rid(driver, "post_body_field")
    body.click()
    sleep_h(0.5, 1.0)
    # 分段输入，每段后稍微停一下（拟人化）
    paragraphs = BODY.split("\n\n")
    for i, p in enumerate(paragraphs):
        if i > 0:
            body.send_keys("\n\n")
        body.send_keys(p)
        time.sleep(random.uniform(0.4, 1.0))
    sleep_h(3, 5)
    shot(driver, "07")

    # 7. 提交
    if DRY_RUN:
        print(">>> ⚠️ DRY-RUN：不点 [发帖]")
    else:
        print(">>> 7. 点 [发帖]")
        submit = find_rid(driver, "action_button", timeout=5)
        submit.click()
        sleep_h(5, 8)
        shot(driver, "08")
        print(">>> ✓ 已提交，去 Reddit 看")

    driver.quit()
    print(">>> 完成。截图：/tmp/pub-*.png")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        print(f"\n❌ {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
