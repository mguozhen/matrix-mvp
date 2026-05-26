"""用 UiSelector 找顶栏 ⋮ 菜单（按 content-desc）"""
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
driver.save_screenshot("/tmp/d3-00.png")

print(">>> 全页 source 长度:", len(driver.page_source))
# 把 page_source 存盘检查
with open("/tmp/d3-page.xml", "w") as f:
    f.write(driver.page_source)

# 尝试用 description 找
candidates = [
    'new UiSelector().description("更多选项")',
    'new UiSelector().description("更多")',
    'new UiSelector().description("More")',
    'new UiSelector().description("More options")',
    'new UiSelector().descriptionContains("更多")',
    'new UiSelector().descriptionContains("More")',
    'new UiSelector().className("android.widget.ImageView").descriptionContains("更多")',
    'new UiSelector().resourceId("overflow_menu")',
    'new UiSelector().resourceId("post_actions_overflow")',
]
btn = None
for sel in candidates:
    try:
        el = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
        if el.is_displayed():
            print(f">>> ✓ 找到: {sel}, bounds={el.location}, size={el.size}")
            btn = el
            break
    except Exception:
        pass

if not btn:
    print(">>> 用 selector 没找到。截图 /tmp/d3-page.xml")
    # 列出所有 ImageView 按钮的位置
    print(">>> 所有 ImageView 候选：")
    imgs = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.ImageView")
    for i, im in enumerate(imgs[:15]):
        try:
            loc = im.location
            sz = im.size
            cd = im.get_attribute("content-desc")
            if cd or loc["y"] < 300:
                print(f"   #{i} loc={loc} size={sz} desc={cd!r}")
        except Exception:
            pass
    driver.quit()
    raise SystemExit(1)

print(">>> 点 ⋮")
btn.click()
time.sleep(2)
driver.save_screenshot("/tmp/d3-menu.png")

# 找 [删除]
print(">>> 找 [删除] 选项")
del_btn = None
for sel in [
    'new UiSelector().text("删除")',
    'new UiSelector().text("删除帖子")',
    'new UiSelector().text("Delete")',
    'new UiSelector().textContains("删除")',
]:
    try:
        b = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
        if b.is_displayed():
            print(f">>> ✓ 命中 {sel}")
            del_btn = b
            break
    except Exception:
        pass

if del_btn:
    del_btn.click()
    time.sleep(2)
    driver.save_screenshot("/tmp/d3-confirm.png")

    # 确认对话框
    print(">>> 确认删除")
    for sel in [
        'new UiSelector().text("删除").clickable(true)',
        'new UiSelector().text("是").clickable(true)',
        'new UiSelector().text("Delete").clickable(true)',
        'new UiSelector().text("确认")',
    ]:
        try:
            b = driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, sel)
            if b.is_displayed():
                print(f">>> ✓ 命中 {sel}")
                b.click()
                break
        except Exception:
            pass
    time.sleep(3)
    driver.save_screenshot("/tmp/d3-done.png")
    print(">>> ✓ 完成")
else:
    print(">>> ❌ 没找到 [删除]，看 /tmp/d3-menu.png")

driver.quit()
