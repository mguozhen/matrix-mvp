"""补完正文 + 发帖（精简版避免 USB 超时）"""
import time
import sys
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

# 短版正文（核心信息 + 简短 disclosure）
BODY = """I've been working on Review Analyzer, an open-source MCP server (MIT) that lets Claude/Cursor/Cline run voice-of-customer analysis on Amazon products in one prompt.

Inputs: an ASIN (auto-fetches reviews from 10 markets, free 100 calls/month) or a CSV.
Outputs: markdown report, structured JSON, and a black-gold HTML dashboard with sentiment, pain points, and listing improvement suggestions.

Disclosure: I work with the Shulex VOC team; the API is theirs. The wrapping tool is open-source and free. Built it because I wanted an MCP-native interface for myself.

Stack: Python + uvx (one-line install), 6 MCP tools, optional Claude API.

GitHub: github.com/mguozhen/voc-amazon-reviews

Feedback welcome — especially on what other review sources or pain-point taxonomies you'd add."""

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
driver.save_screenshot("/tmp/fin-00.png")

# 1. 点正文输入框
print(">>> 1. 点正文输入框")
body = driver.find_element(
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("post_body_field")'
)
body.click()
time.sleep(1)

# 2. 输入正文（一次性 send_keys 避免多次往返）
print(">>> 2. 输入正文（一次性发送）")
body.send_keys(BODY)
time.sleep(3)
driver.save_screenshot("/tmp/fin-01-body.png")

# 3. 点发帖
print(">>> 3. 点 [发帖]")
submit = driver.find_element(
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("action_button")'
)
submit.click()
time.sleep(6)
driver.save_screenshot("/tmp/fin-02-submitted.png")
print(">>> ✓ 完成。看截图")
driver.quit()
