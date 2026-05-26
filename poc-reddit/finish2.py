"""关掉"输入链接"框 + 填正文 + 发帖"""
import time
import sys
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

BODY = "I've been working on Review Analyzer, an open-source MCP server (MIT) that lets Claude/Cursor/Cline run voice-of-customer analysis on Amazon products in one prompt.\n\nInputs: an ASIN (auto-fetches reviews from 10 markets, free 100 calls/month) or a CSV.\n\nOutputs: markdown report, structured JSON, and a black-gold HTML dashboard with sentiment, pain points, and listing improvement suggestions.\n\nDisclosure: I work with the Shulex VOC team; the API is theirs. The wrapping tool is open-source and free.\n\nStack: Python + uvx, 6 MCP tools, optional Claude API.\n\nGitHub: github.com/mguozhen/voc-amazon-reviews\n\nFeedback welcome."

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
driver.save_screenshot("/tmp/f2-00.png")

# 1. 看是否有"输入链接"框，点 X 关掉
page = driver.page_source
if "输入链接" in page:
    print(">>> 检测到 '输入链接' 框，按 BACK 键关闭")
    driver.press_keycode(4)  # KEYCODE_BACK
    time.sleep(1.5)
    driver.save_screenshot("/tmp/f2-01-after-back.png")

# 2. 点正文输入框
print(">>> 点正文输入")
body = driver.find_element(
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("post_body_field")'
)
body.click()
time.sleep(1)

# 3. 输入正文
print(">>> 输入正文")
body.send_keys(BODY)
time.sleep(3)
driver.save_screenshot("/tmp/f2-02-body.png")

# 4. 点发帖
print(">>> 点 [发帖]")
submit = driver.find_element(
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("action_button")'
)
submit.click()
time.sleep(7)
driver.save_screenshot("/tmp/f2-03-submitted.png")
print(">>> ✓ 完成")
driver.quit()
