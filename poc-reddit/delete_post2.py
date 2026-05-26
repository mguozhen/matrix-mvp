"""精准点顶栏 ⋮ 菜单"""
import time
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
driver.save_screenshot("/tmp/d2-00.png")

# 顶栏 ⋮ 大约 x=900-940, y=80-130
# 试 3 个位置
for label, coord in [("attempt-A 910,100", (910, 100)), ("attempt-B 880,100", (880, 100)), ("attempt-C 940,100", (940, 100))]:
    print(f">>> 尝试点 ⋮ at {coord}")
    driver.tap([coord])
    time.sleep(2)
    page = driver.page_source
    if "删除" in page or "Delete" in page or "举报" in page or "复制" in page:
        print(f">>> ✓ {label} 弹出菜单了")
        driver.save_screenshot(f"/tmp/d2-menu-{label.replace(',','-')}.png")
        break
    else:
        print(f"   未命中，page len={len(page)}")
else:
    print(">>> ❌ 3 次都没找到 ⋮")
    driver.quit()
    raise SystemExit(1)

# 找 [删除]
for sel in [
    'new UiSelector().text("删除")',
    'new UiSelector().textContains("删除")',
    'new UiSelector().text("Delete")',
]:
    try:
        btn = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
        if btn.is_displayed():
            print(f">>> 点 {sel}")
            btn.click()
            break
    except Exception:
        pass

time.sleep(2)
driver.save_screenshot("/tmp/d2-after-delete.png")

# 确认对话框
time.sleep(1)
for sel in [
    'new UiSelector().text("删除").clickable(true)',
    'new UiSelector().text("是")',
    'new UiSelector().text("确认")',
    'new UiSelector().text("Delete").clickable(true)',
]:
    try:
        btn = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
        if btn.is_displayed():
            print(f">>> 确认: {sel}")
            btn.click()
            break
    except Exception:
        pass

time.sleep(3)
driver.save_screenshot("/tmp/d2-final.png")
print(">>> 完成")
driver.quit()
