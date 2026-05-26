"""
调试工具：dump 当前屏幕的 UI 层级，找到 Reddit App 各按钮的 resource-id / accessibility-id。

跑法：
    python3 inspect_ui.py

输出 ui_dump.xml 到当前目录，用 grep 找你需要的元素。
"""
import subprocess
import sys


def dump_ui():
    print(">>> 导出当前手机屏幕 UI 层级...")
    subprocess.run(["adb", "shell", "uiautomator", "dump", "/sdcard/ui.xml"], check=True)
    subprocess.run(["adb", "pull", "/sdcard/ui.xml", "ui_dump.xml"], check=True)
    print(">>> 已保存到 ui_dump.xml")
    print(">>> 用 grep 找你要的元素，比如：")
    print("    grep -o 'resource-id=\"[^\"]*post[^\"]*\"' ui_dump.xml | sort -u")
    print("    grep -o 'content-desc=\"[^\"]*\"' ui_dump.xml | sort -u | head -20")


if __name__ == "__main__":
    dump_ui()
