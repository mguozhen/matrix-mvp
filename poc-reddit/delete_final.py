"""用户主页找到 post_overflow (⋮)，点击 → 删除 → 确认"""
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

driver = webdriver.Remote("http://127.0.0.1:4723", options=opts)
time.sleep(2)
driver.save_screenshot("/tmp/df-00.png")

# 1. 点 post_overflow（⋮）
print(">>> 1. 点帖子 ⋮（post_overflow）")
overflow = driver.find_element(
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("post_overflow")'
)
overflow.click()
time.sleep(2)
driver.save_screenshot("/tmp/df-01-menu.png")

# 2. 找 [删除]
print(">>> 2. 找 [删除]")
del_btn = None
page = driver.page_source
print(f"   menu 包含 '删除': {'删除' in page}")
print(f"   menu 包含 'Delete': {'Delete' in page}")

for sel in [
    'new UiSelector().text("删除")',
    'new UiSelector().textContains("删除")',
    'new UiSelector().text("Delete")',
    'new UiSelector().textContains("Delete")',
]:
    try:
        b = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
        if b.is_displayed():
            print(f"   ✓ 命中: {sel}")
            del_btn = b
            break
    except Exception:
        pass

if not del_btn:
    print(">>> ❌ 菜单里没找到删除")
    driver.quit()
    sys.exit(1)

del_btn.click()
time.sleep(2)
driver.save_screenshot("/tmp/df-02-confirm-dialog.png")

# 3. 确认删除
print(">>> 3. 确认删除对话框")
for sel in [
    'new UiSelector().text("删除").clickable(true)',
    'new UiSelector().text("是").clickable(true)',
    'new UiSelector().text("Delete").clickable(true)',
    'new UiSelector().text("确认").clickable(true)',
    'new UiSelector().text("是的").clickable(true)',
    'new UiSelector().text("Yes").clickable(true)',
]:
    try:
        b = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
        if b.is_displayed():
            print(f"   ✓ 命中: {sel}")
            b.click()
            break
    except Exception:
        pass

time.sleep(3)
driver.save_screenshot("/tmp/df-03-done.png")
print(">>> ✓ 完成")
driver.quit()
