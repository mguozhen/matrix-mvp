"""删掉当前 r/test 测试帖。

当前在帖子详情页，点右上角 ⋮ → 选 [删除] → 确认。
"""
import time
import sys
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

opts = UiAutomator2Options()
opts.udid = "ACMF6R2310005167"
opts.platform_name = "Android"
opts.automation_name = "UiAutomator2"
opts.no_reset = True
opts.set_capability("appium:autoLaunch", False)
opts.set_capability("appium:skipServerInstallation", True)
opts.set_capability("appium:skipDeviceInitialization", True)
opts.new_command_timeout = 300

print(">>> 连接 Appium...")
driver = webdriver.Remote("http://127.0.0.1:4723", options=opts)
time.sleep(2)
driver.save_screenshot("/tmp/del-00-before.png")

# ── 1. 找帖子右侧的 ⋮ 菜单 ──
# 截图分析：帖子卡片 ⋮ 大约在 (1020, 280)（在 r/test logo 那一行的右边）
# 顶栏 ⋮ 在 (1020, 100)
print(">>> 1. 点帖子 ⋮ 菜单（坐标 1020, 280）")
driver.tap([(1020, 280)])
time.sleep(2)
driver.save_screenshot("/tmp/del-01-menu.png")

# 看菜单弹了什么
page = driver.page_source
print(">>> 菜单包含: 删除={}, Delete={}".format("删除" in page, "Delete" in page))

# ── 2. 点 [删除] ──
if "删除" in page or "Delete" in page:
    print(">>> 2. 点 [删除]")
    for sel in [
        'new UiSelector().text("删除")',
        'new UiSelector().textContains("删除")',
        'new UiSelector().text("Delete")',
    ]:
        try:
            btn = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
            if btn.is_displayed():
                btn.click()
                break
        except Exception:
            pass
    time.sleep(2)
    driver.save_screenshot("/tmp/del-02-confirm.png")

    # ── 3. 确认删除 ──
    print(">>> 3. 确认删除")
    page2 = driver.page_source
    for sel in [
        'new UiSelector().text("删除").className("android.widget.Button")',
        'new UiSelector().text("删除")',
        'new UiSelector().text("Delete")',
        'new UiSelector().text("确认")',
        'new UiSelector().text("是")',
    ]:
        try:
            btn = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
            if btn.is_displayed():
                btn.click()
                print(f"   命中: {sel}")
                break
        except Exception:
            pass
    time.sleep(3)
    driver.save_screenshot("/tmp/del-03-done.png")
    print(">>> ✓ 完成")
else:
    print(">>> ⚠️ 菜单没有[删除]选项，看截图")

driver.quit()
