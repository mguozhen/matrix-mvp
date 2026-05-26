"""仅尝试点发帖 + 检查是否成功"""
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
opts.new_command_timeout = 600

driver = webdriver.Remote("http://127.0.0.1:4723", options=opts)
time.sleep(2)
driver.save_screenshot("/tmp/js-00.png")

# 看是否发帖按钮可用
print(">>> 找 action_button")
sub = driver.find_element(
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("action_button")'
)
enabled = sub.get_attribute("enabled")
clickable = sub.get_attribute("clickable")
print(f"   enabled={enabled}, clickable={clickable}")
print(f"   location={sub.location}, size={sub.size}")

# 尝试用底层 EditText 输入正文
print(">>> 找所有 EditText 看哪些是正文")
edits = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
print(f"   找到 {len(edits)} 个 EditText")
for i, e in enumerate(edits):
    try:
        loc = e.location
        sz = e.size
        text = e.text or ""
        print(f"   #{i} loc={loc}, size={sz}, text='{text[:40]}'")
    except Exception:
        pass

# 找第二个 EditText（正文，第一个是标题）
if len(edits) >= 2:
    body_edit = edits[1]
    print(">>> 用 EditText[1] 输入正文")
    body_edit.click()
    time.sleep(0.7)
    body_edit.send_keys("Open-source MCP server for Amazon review analysis. Paste ASIN, get sentiment + pain points + listing improvements. Disclosure: I work with Shulex VOC team. GitHub: mguozhen/voc-amazon-reviews")
    time.sleep(2)
    driver.save_screenshot("/tmp/js-01-typed.png")

print(">>> 点 [发帖]")
sub.click()
time.sleep(7)
driver.save_screenshot("/tmp/js-02-submitted.png")
print(">>> 完成")
try:
    driver.quit()
except Exception:
    pass
