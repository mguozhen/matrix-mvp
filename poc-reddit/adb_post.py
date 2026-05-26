"""Reddit 发帖 PoC v2 · 纯 ADB · 解决了搜索框聚焦 + sub 精准定位

前置：手机停在 "选择社区/标题/正文" 创建页（点底部 + → 创建 post）

跑法:
    python3 adb_post.py
"""
import random
import re
import subprocess
import time
import sys

# ── 创建页坐标（1080x2298, dump 自 21:47）──
COORD = {
    "community_selector": (252, 341),
    "title_field":        (540, 466),
    "body_field":         (540, 604),
    "submit_button":      (954, 174),
}

POST_TARGET = "test"
POST_TITLE  = "Testing automation framework"
POST_BODY   = "Hey reddit, just running a quick test to see how this works. Got my coffee ready and figured I would say hi to the community."

DRY_RUN = True   # True = 不点最终"发帖"按钮


def adb(*args, capture=True):
    return subprocess.run(["adb", *args], capture_output=capture, text=True, check=False)


def shell(cmd: str):
    return adb("shell", cmd)


def sleep_h(lo=0.4, hi=1.8):
    time.sleep(random.uniform(lo, hi))


def tap(x, y, jitter=5):
    x += random.randint(-jitter, jitter)
    y += random.randint(-jitter, jitter)
    shell(f"input tap {x} {y}")


def input_text_safe(text: str, per_char_delay=(0.04, 0.14)):
    """逐字输入，跳过引号特殊字符。空格用 %s。"""
    for ch in text:
        if ch == " ":
            shell("input text %s")
        elif ch == "\n":
            shell("input keyevent KEYCODE_ENTER")
        elif ch in "'\"`\\":
            continue  # 跳过引号防转义炸
        elif ch.isalnum() or ch in ".,!?-:_/()[]":
            # 用 single quote 包裹一个字符，避免 shell 解释
            shell(f"input text {ch!r}")
        else:
            continue
        time.sleep(random.uniform(*per_char_delay))


def dump_ui():
    shell("uiautomator dump /sdcard/ui.xml")
    adb("pull", "/sdcard/ui.xml", "/tmp/ui.xml")
    with open("/tmp/ui.xml") as f:
        return f.read()


def find_node_by_text(xml, text_contains: str, prefer_subreddit=False):
    """从 XML 找到包含某文本的节点，返回中心坐标。"""
    nodes = re.findall(r"<node[^/>]+/?>", xml)
    candidates = []
    for n in nodes:
        tx_m = re.search(r'text="([^"]*)"', n)
        if not tx_m or text_contains.lower() not in tx_m.group(1).lower():
            continue
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', n)
        if not b:
            continue
        x1, y1, x2, y2 = map(int, b.groups())
        candidates.append((tx_m.group(1), (x1 + x2) // 2, (y1 + y2) // 2))

    if not candidates:
        return None

    if prefer_subreddit:
        # 精确匹配 r/test (不是 r/testing) 优先
        exact = [c for c in candidates if re.match(r"^r/" + text_contains + r"$", c[0], re.I)]
        if exact:
            return exact[0][1], exact[0][2]

    return candidates[0][1], candidates[0][2]


def find_node_by_rid(xml, rid: str):
    """通过 resource-id 找节点中心。"""
    nodes = re.findall(r"<node[^/>]+/?>", xml)
    for n in nodes:
        if f'resource-id="{rid}"' not in n:
            continue
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', n)
        if not b:
            continue
        x1, y1, x2, y2 = map(int, b.groups())
        return (x1 + x2) // 2, (y1 + y2) // 2
    return None


def screenshot(name: str):
    p = f"/tmp/poc-{name}.png"
    subprocess.run(f"adb exec-out screencap -p > {p}", shell=True, check=False)
    return p


def check_create_page():
    """确认在创建页（有 community_selector）。"""
    xml = dump_ui()
    if "community_selector" not in xml:
        # 顺便检查是否在 "保存草稿" 对话框
        if "保存草稿" in xml or "Save draft" in xml:
            raise RuntimeError(
                "❌ 当前停在'保存草稿？'对话框。请先在手机上点 [放弃]，然后\n"
                "   重新进入 Reddit App → 点底部 + → 创建 Post"
            )
        raise RuntimeError(
            "❌ 不在创建页。请手机上：Reddit App → 底部 + → 创建 Post"
        )
    return xml


def main():
    print(">>> 检查 Reddit 创建页状态...")
    check_create_page()
    screenshot("01-create-page")

    # ── 1. 点 [选择社区] ──────────────
    print(">>> 1. 点击 [选择社区]")
    sleep_h()
    tap(*COORD["community_selector"])
    sleep_h(1.5, 2.5)
    xml = dump_ui()
    screenshot("02-community-picker")

    # ── 2. 点搜索框（聚焦输入）─────────
    # 搜索框是 "搜索社区" hint 的 EditText，找它
    print(">>> 2. 找搜索框 + 点击聚焦")
    search_coord = None
    # 搜索框通常在顶部 y<400 且 class 是 EditText
    nodes = re.findall(r"<node[^/>]+/?>", xml)
    for n in nodes:
        if "EditText" not in (re.search(r'class="([^"]*)"', n) or [""]).group(1) if re.search(r'class="([^"]*)"', n) else "":
            continue
    # 简化：盲点屏幕顶部搜索框区域 (540, 245)
    search_coord = (540, 245)
    tap(*search_coord)
    sleep_h(0.6, 1.2)
    screenshot("03-search-focused")

    # ── 3. 输入 sub 名 ──────────────
    print(f">>> 3. 输入: {POST_TARGET}")
    input_text_safe(POST_TARGET)
    sleep_h(1.5, 2.5)
    xml = dump_ui()
    screenshot("04-after-search")

    # ── 4. 找到 r/test 的精确行点击 ──
    print(f">>> 4. 找到 r/{POST_TARGET} 行点击")
    coord = find_node_by_text(xml, POST_TARGET, prefer_subreddit=True)
    if not coord:
        print(f"⚠️ 没找到 r/{POST_TARGET} 行，尝试找包含 'test' 的任意结果")
        coord = find_node_by_text(xml, POST_TARGET)
    if not coord:
        raise RuntimeError(f"找不到 r/{POST_TARGET} 搜索结果。看 /tmp/poc-04-after-search.png")
    print(f"   命中位置: {coord}")
    sleep_h()
    tap(*coord)
    sleep_h(2.0, 3.0)
    screenshot("05-after-pick-sub")

    # ── 5. 验证回到了创建页 ────────────
    xml = dump_ui()
    if "post_title_field" not in xml:
        raise RuntimeError("点完 sub 后没回到创建页，看 05 截图")

    # ── 6. 点标题输入框 ───────────────
    print(">>> 5. 点击 [标题]")
    sleep_h()
    coord = find_node_by_rid(xml, "post_title_field") or COORD["title_field"]
    tap(*coord)
    sleep_h(0.5, 1.0)

    print(f">>> 6. 输入标题: {POST_TITLE}")
    input_text_safe(POST_TITLE)
    sleep_h(1.0, 2.0)
    screenshot("06-after-title")

    # ── 7. 点正文输入框 ───────────────
    xml = dump_ui()
    print(">>> 7. 点击 [正文]")
    sleep_h()
    coord = find_node_by_rid(xml, "post_body_field") or COORD["body_field"]
    tap(*coord)
    sleep_h(0.5, 1.0)

    print(">>> 8. 输入正文")
    input_text_safe(POST_BODY)
    sleep_h(2.5, 4.0)
    screenshot("07-after-body")

    # ── 8. 提交 ──────────────────────
    if DRY_RUN:
        print(">>> ⚠️ DRY-RUN 模式：不点 [发帖]。检查 07-after-body.png 后改 DRY_RUN=False")
    else:
        print(">>> 9. 点击 [发帖]")
        sleep_h()
        tap(*COORD["submit_button"])
        sleep_h(3, 5)
        screenshot("08-after-submit")

    print(">>> 完成。截图：/tmp/poc-*.png")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)
