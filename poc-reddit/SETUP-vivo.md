# Vivo 手机 USB 调试配置（OriginOS / FuntouchOS）

> Vivo 的 USB 调试比 OPPO 多一道"互联网账号验证"，跟着步骤走 8-10 分钟搞定。

---

## 第 1 步 · 开开发者模式

1. **设置** → **我的设备** → **更多参数与信息** → **软件版本号**
2. **连续点击 7 次** "软件版本号"
3. 输入锁屏密码（如有）→ 出现"您已处于开发者模式"

---

## 第 2 步 · 进开发者选项

1. **设置** → **系统管理** → **开发者选项**
   - OriginOS 4 路径：**设置** → **更多设置** → **开发者选项**
2. **顶部开关打开** "开发者选项"（默认是关的）

---

## 第 3 步 · 启用 USB 调试（核心）

按顺序打开这 4 个开关：

| 开关 | 必须开 | 备注 |
|---|---|---|
| ✅ **USB 调试** | 是 | ADB 基础功能 |
| ✅ **USB 模拟点击** | 是 | **Vivo 独有**，没开不能模拟 tap/swipe |
| ✅ **USB 安装** | 是 | 允许通过 USB 装 App |
| ✅ **保持唤醒状态** | 是 | 充电时不锁屏 |
| ⚠️ **禁止权限监控** | 推荐 | 应用管理 → 找 Reddit → 权限设置 |

打开 **USB 调试** 时会弹窗 "您需要使用 vivo 账号验证身份"：
- 没 vivo 账号 → 现场注册（手机号收码即可）
- 有账号 → 输入密码验证一次

---

## 第 4 步 · 接 Mac

1. 用 **数据线**（非纯充电线）USB-C 接 Mac
2. 手机顶部下拉 → "正在通过 USB 充电" → 点开 → 选 **"传输文件"** 或 **"MTP"**
3. 立刻弹窗 "允许 USB 调试吗？" → **勾选"一律允许此电脑调试"** → 允许

---

## 第 5 步 · Mac 验证

```bash
adb devices
```

期望输出：
```
List of devices attached
XXXXXXXX    device
```

✅ 看到 `device` 就成功了。

---

## Vivo 常见坑

| 现象 | 解决 |
|---|---|
| `unauthorized` | 手机端没勾"一律允许"，重新接线点允许 |
| `offline` | 拔线重插；或重启 adb：`adb kill-server && adb start-server` |
| 调用 `input tap` 没反应 | "USB 模拟点击"没开 |
| 反复弹"允许调试" | Vivo 账号没登录验证，回开发者选项再点 USB 调试触发验证 |
| Appium 启动失败 | OriginOS 后台清理太狠，需要把 `io.appium.uiautomator2.server` 加入「i 管家 → 后台高耗电管控」白名单 |
| 自动断开 | 充电时也要保持锁屏不熄屏，「保持唤醒状态」必开 |

---

## 完成后告诉我

跑：
```bash
adb devices
adb shell getprop ro.product.model
adb shell getprop ro.build.version.release
```

把输出贴给我，我确认设备状态后立刻跑 PoC 第一次。
