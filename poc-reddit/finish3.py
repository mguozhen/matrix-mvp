"""彻底解决：找链接框 X、填正文、点发帖"""
import time
import sys
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

BODY = "I've been working on Review Analyzer, an open-source MCP server (MIT) that lets Claude/Cursor/Cline run voice-of-customer analysis on Amazon products.\n\nInputs: an ASIN or CSV. Outputs: markdown report, JSON, and an HTML dashboard with sentiment, pain points, and listing improvements.\n\nDisclosure: I work with the Shulex VOC team. The wrapping tool is open-source and free.\n\nGitHub: github.com/mguozhen/voc-amazon-reviews"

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

# 1. 处理可能存在的"输入链接"框
print(">>> Step 1: 检查并关闭'输入链接'框")
try:
    # 找带"输入链接" hint 的 EditText 旁边的 X
    page = driver.page_source
    if "输入链接" in page:
        # 找一个清空按钮（通常是 contentDescription 含"清空"或 "Clear"）
        # 或者直接 dump 找右边的 ImageButton
        import re
        # dump
        nodes = re.findall(r'<node[^/>]+/?>', page)
        for n in nodes:
            cd = re.search(r'content-desc="([^"]*)"', n)
            if cd and ("清空" in cd.group(1) or "Clear" in cd.group(1)):
                print(f"   找到清空按钮 desc={cd.group(1)}")
                # 提取 bounds 后点击
                b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', n)
                if b:
                    x1,y1,x2,y2 = map(int,b.groups())
                    driver.tap([( (x1+x2)//2, (y1+y2)//2 )])
                    time.sleep(1)
                    print(">>>   ✓ 点了清空按钮")
                    break
        else:
            # 没找到清空按钮，盲点链接框 X
            # X 在链接框右端，估计位置 (1024, 728)
            print(">>>   盲点 X (1024, 728)")
            driver.tap([(1024, 728)])
            time.sleep(1)
except Exception as e:
    print(f"   ⚠️ 处理链接框出错: {e}")

driver.save_screenshot("/tmp/f3-01-after-link-close.png")

# 2. 点正文输入框
print(">>> Step 2: 点正文")
body = driver.find_element(
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("post_body_field")'
)
body.click()
time.sleep(1)
driver.save_screenshot("/tmp/f3-02-body-focused.png")

# 3. 输入正文
print(">>> Step 3: 输入正文")
body.send_keys(BODY)
time.sleep(3)
driver.save_screenshot("/tmp/f3-03-body-typed.png")

# 4. 点发帖
print(">>> Step 4: 点 [发帖]")
submit = driver.find_element(
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("action_button")'
)
submit.click()
time.sleep(8)
driver.save_screenshot("/tmp/f3-04-submitted.png")
print(">>> ✓ 完成")

try:
    driver.quit()
except Exception:
    pass
