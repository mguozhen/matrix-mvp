# Reddit 发帖 PoC · Android + Appium

> 目标：Mac 端 Python 脚本控制手机，自动在 Reddit 发一条帖子。拟人化（随机延迟 / 模拟滚动 / 错字回删）。

## 当前状态
- ✅ ADB 1.0.41 已装
- ✅ Appium 3.4.2 已装
- ✅ uiautomator2 driver 7.5.1 已装
- ✅ Python Appium Client 已装
- ⏳ **下一步：手机端开 USB 调试 → 接 Mac → 跑通**

---

## 手机端配置（OPPO/OnePlus/Vivo ColorOS / OriginOS）

### 1. 开开发者模式
1. **设置** → **关于手机** → **版本信息**
2. 找到 **版本号** / **OriginOS 版本** / **ColorOS 版本**
3. **连续点击 7 次**，弹出 "您已处于开发者模式"

### 2. 启用 USB 调试
1. **设置** → **系统设置** → **开发者选项**（OPPO/OnePlus 在「其他设置」下）
2. 打开 **USB 调试**
3. 打开 **USB 调试（安全设置）** ← 这一项必开，否则不能模拟点击
4. **OPPO 专属**：还要打开 **"禁止权限监控"**（设置 → 应用管理 → 找到 Reddit → 权限）

### 3. 连接 Mac
1. USB-C 数据线接 Mac（必须 **数据线**，不是纯充电线）
2. 手机弹出 "USB 用途" → 选 **"传输文件"** 或 **"MTP"**
3. 弹出 "允许 USB 调试吗" → **勾选"一律允许"** → 允许

### 4. 验证连接
回到 Mac，跑：
```bash
adb devices
```
应该看到类似：
```
List of devices attached
XXXXXXXX  device
```

如果是 `unauthorized`：手机上重新允许 USB 调试。

---

## OPPO/Vivo 常见陷阱

| 问题 | 解决 |
|---|---|
| `adb devices` 显示 `offline` | 拔线重插，手机重新点"允许 USB 调试" |
| 调用 input tap 没反应 | 「USB 调试（安全设置）」没开 |
| 自动锁屏导致中断 | 开「保持唤醒状态」(开发者选项内) |
| Appium 连接超时 | OPPO 的"应用自启动"白名单加 io.appium.uiautomator2.server |
| 中文输入乱码 | 设置默认输入法为 ADBKeyBoard（PoC 阶段先用英文规避） |

---

## 跑 PoC

确认 `adb devices` 看到设备后：

```bash
cd /Users/guozhen/matrix-mvp/poc-reddit

# Terminal 1: 启动 Appium server
appium

# Terminal 2: 跑 PoC
python3 post.py
```

---

## 文件说明
- `post.py` — PoC 主脚本（连接设备 → 启动 Reddit → 发帖）
- `human.py` — 拟人化模块（随机延迟 / 模拟滑动 / 错字回删）
- `config.py` — 配置（设备 UDID、subreddit、帖子内容）
- `inspect_ui.py` — 用 Appium Inspector 模式查 UI 元素 ID（调试用）
