"""极简：挂上 Appium 直接点 [发帖]，发掉当前页面"""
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
driver.save_screenshot("/tmp/submit-before.png")

# 找 [发帖] 按钮 —— 多种选择器尝试
btn = None
for sel in [
    'new UiSelector().resourceId("action_button")',
    'new UiSelector().text("发帖")',
    'new UiSelector().textContains("发帖")',
    'new UiSelector().description("发帖")',
]:
    try:
        el = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
        if el.is_displayed():
            print(f">>> 找到: {sel}")
            btn = el
            break
    except Exception as e:
        continue

if not btn:
    print(">>> ❌ 没找到 [发帖] 按钮")
    driver.save_screenshot("/tmp/submit-no-btn.png")
    sys.exit(1)

print(">>> 点 [发帖]")
btn.click()
time.sleep(5)
driver.save_screenshot("/tmp/submit-after.png")
print(">>> ✓ 已点。看 /tmp/submit-after.png 验证")
driver.quit()
