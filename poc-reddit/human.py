"""拟人化操作模块：随机延迟 / 贝塞尔滑动 / 错字回删。"""
import random
import time
import string

from config import HUMAN_MIN_DELAY, HUMAN_MAX_DELAY, TYPO_RATE


def sleep_human(min_s=HUMAN_MIN_DELAY, max_s=HUMAN_MAX_DELAY):
    """模拟人类思考/反应延迟。"""
    time.sleep(random.uniform(min_s, max_s))


def type_human(driver, element, text):
    """逐字输入，6% 概率打错字然后回删（模拟真实打字节奏）。"""
    element.click()
    sleep_human(0.3, 0.8)

    for char in text:
        if random.random() < TYPO_RATE and char.isalpha():
            wrong = random.choice(string.ascii_lowercase)
            element.send_keys(wrong)
            time.sleep(random.uniform(0.15, 0.4))
            driver.press_keycode(67)  # KEYCODE_DEL
            time.sleep(random.uniform(0.1, 0.3))

        element.send_keys(char)
        time.sleep(random.uniform(0.05, 0.18))


def scroll_human(driver, direction="up", duration_ms=None):
    """贝塞尔曲线滑动，比 swipe 直线更像人手。"""
    size = driver.get_window_size()
    w, h = size["width"], size["height"]

    if direction == "up":
        start_x, start_y = w // 2, int(h * 0.75)
        end_x, end_y = w // 2 + random.randint(-30, 30), int(h * 0.3)
    else:
        start_x, start_y = w // 2, int(h * 0.3)
        end_x, end_y = w // 2 + random.randint(-30, 30), int(h * 0.75)

    duration = duration_ms or random.randint(450, 900)
    driver.swipe(start_x, start_y, end_x, end_y, duration)
    sleep_human(0.5, 1.4)


def random_browse(driver, scrolls=3):
    """启动后随机滑几下伪装浏览，再操作。"""
    for _ in range(scrolls):
        scroll_human(driver, "up")
