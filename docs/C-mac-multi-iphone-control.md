# Mac 同时控制 4 台 iPhone · 操作手册

> ⚠️ **重要勘误**：plan 文件原本说"用 scrcpy 控制 4 台 iPhone"是错的。**scrcpy 只支持 Android**。iPhone 投屏到 Mac 必须用别的方案。本文档给出 iPhone 真实可行的方案。

---

## 一、关键事实

**Mac 完全控制 iPhone 在 MVP 阶段不可行**，原因：
- Apple 不允许第三方在 Mac 端"键鼠操作" iPhone（不像 Android 的 ADB）
- 唯一能 Mac 端控制 iPhone 的方案是 **WebDriverAgent + tidevice**（需要 $99 Apple Developer 账号 + Xcode 配置 + 开 iOS 开发者模式）
- 开了 iOS 开发者模式后 TT/IG **能检测到**，新号会被打低信任分

**MVP 阶段的现实方案**：
- **投屏到 Mac 看**（不控制） → QuickTime（免费）或 Reflector 4（$19.99）
- **操作仍在 iPhone 本机做** → 4 台手机一字排开手动点

这听起来"慢"，但对 4 台规模 MVP 反而最安全，每天 30-60 分钟全部 4 台账号都过一遍。

---

## 二、方案对比

| 方案 | 成本 | 同时投屏台数 | 能否 Mac 端控制 | 推荐度 |
|---|---|---|---|---|
| **QuickTime Player**（自带） | 免费 | 多窗口可开 N 台 | ❌ 只能看 | ★★★★ |
| Reflector 4 | $19.99 一次性 | 4 台同屏 AirPlay | ❌ | ★★★ |
| AirServer | $19.99 一次性 | 4 台同屏 AirPlay | ❌ | ★★★ |
| 5KPlayer | 免费 | 1 台 | ❌ | ★★ |
| **WebDriverAgent + tidevice** | $99/年（Apple Dev） | N 台 | ✅ | Phase 2 用 |
| iMyFone MirrorTo | $24/月 | 1 台 | ✅（受限） | ★★ |

---

## 三、推荐方案：QuickTime 多窗口（免费，MVP 用）

### 前置条件
- 4 台 iPhone 用 USB-C 或 Lightning 线接 Mac
- 第一次连接时 iPhone 上点"信任此电脑"

### 操作步骤

**Step 1**：打开 QuickTime Player（在 Applications 里）

**Step 2**：菜单栏 → File → New Movie Recording

**Step 3**：录制窗口里点击录制按钮**旁边的小箭头** → 选 Camera → 选你的 iPhone

**Step 4**：**重复 Step 2-3 三次**，分别选另外 3 台 iPhone

**Step 5**：4 个 QuickTime 窗口拖到屏幕上四角，铺成 2×2 网格

**Step 6**：4 台 iPhone 物理上排成 2×2 摆在键盘前，手指点 iPhone 本机操作，眼睛看 Mac 屏幕投屏

### 这套布局的好处
- 一眼看到 4 个号的当前状态
- 可以快速截图归档（Cmd+Shift+5 截录任意一个窗口）
- 不依赖外部 App、不影响 iPhone 风控信号
- 录屏取证方便（封号申诉用）

---

## 四、备选方案：Reflector 4（$19.99，AirPlay 流派）

如果你不想用 USB 线，想 4 台 iPhone 无线投屏：

### 步骤
1. Mac 装 Reflector 4（https://reflector.app）
2. 4 台 iPhone 都连**同一个 Wi-Fi**
3. 每台 iPhone：控制中心 → Screen Mirroring → 选你的 Mac
4. Reflector 自动 2×2 排列 4 个 iPhone 画面

### 限制
- 无线投屏对路由器压力大，4 台同时可能掉帧
- AirPlay 要求 iPhone 和 Mac 同 Wi-Fi 网段 → **不利于"每台手机独立 SIM 蜂窝数据"的策略**
- 不推荐用于矩阵主力，仅适合录制演示用

---

## 五、Phase 2 才用：tidevice + WebDriverAgent（自动化）

**90 天验证跑通后**才考虑：

1. 注册 Apple Developer 账号（$99/年）
2. Xcode 编译并签名 WebDriverAgentRunner
3. 用真实证书安装到 4 台 iPhone（**不需要开 iOS 开发者模式**）
4. Mac 上跑 tidevice 控制 iPhone

```bash
# Phase 2 预备命令（现在不要跑）
pip install tidevice
tidevice list                          # 列出连接的 iPhone
tidevice -u <UDID> wdaproxy            # 启动 WDA 代理
```

**这套不开 iOS 开发者模式的 WDA 才是矩阵专业玩家的标配**。但需要 Apple Dev 账号 + Xcode 学习成本，MVP 阶段不上。

---

## 六、Mac 主控物理布局建议（4 台 iPhone）

```
┌────────────────────────────────────┐
│        Mac 显示屏（看投屏）         │
│  ┌──────┬──────┐                   │
│  │ #1 TT│ #2 TT│                   │
│  ├──────┼──────┤                   │
│  │ #3 IG│ #4 IG│                   │
│  └──────┴──────┘                   │
└────────────────────────────────────┘
          │ USB-C × 4
   ┌──────┴──────┐
   │  USB Hub    │ ← Anker 7-port $40
   └──┬──┬──┬──┬─┘
      │  │  │  │
      ▼  ▼  ▼  ▼
    📱  📱  📱  📱   ← iPhone 一字排开
   #1  #2  #3  #4    ← 标签贴清楚
```

**物理摆放注意**：
- iPhone 排成一行或 2×2，**贴标签 #1/#2/#3/#4** 避免操作混淆
- 充电线接 USB Hub 而不是 Mac 直接接口，**避免 Mac 端口烧坏**
- 用带独立电源的 Hub（Anker / Sabrent），不要用 bus-powered Hub
- 桌面留个区域记账号信息（小白板或便利贴）

---

## 七、为什么不直接用 Android + scrcpy

如果你完全用 **Android Pixel 6 + scrcpy**，Mac 端能完整键鼠控制，效率高 3-5 倍。但 plan 选了 iPhone 是为了：
- TT/IG 对 iPhone 信任分高 30-50%
- iPhone 转手残值高（90 天验证失败时损失最小）
- 不需要 root / Magisk 反检测栈

**如果你后悔了想改 Android 路线**，告诉我，scrcpy 已经装好了：

```bash
scrcpy --help        # 已经可以跑
scrcpy -s <serial>   # 控制指定设备
scrcpy --tcpip       # 无线 ADB
```

iPhone 路线的"半手动 + Mac 投屏看"反而最适合 MVP 阶段。每天 30-60 分钟够 4 个号。

---

## 八、立刻能做的事（不等设备到货）

1. **现在**：装好 QuickTime（自带，无需安装）
2. **现在**：用你的国行荣耀 USB 接 Mac，试 QuickTime 多窗口（验证流程，不是为了做矩阵）
3. **设备到货后**：4 台 iPhone 一台一台激活，每台独立 Apple ID，立刻贴 #1/#2/#3/#4 标签
4. **激活完成后**：4 台同时插 USB，QuickTime 开 4 个录制窗口，验证铺屏

---

## 九、风险与坑

- **iPhone 多窗口投屏到 QuickTime 时不要勾选"录音"** → 录音会占用麦克风，影响 iPhone 本机其他 App
- **iPhone 长时间 USB 连接发热** → 操作 1 小时拔线休息 10 分钟
- **iPhone 自动锁屏 30 秒会影响投屏**：设置 → 显示与亮度 → 自动锁定 → 调到"永不"（仅在工作时）
- **充电线质量**：用原装或 Anker MFi 认证线，杂牌线可能让 QuickTime 识别不到设备
- **macOS 升级后 QuickTime 偶尔识别不到 iPhone**：重启 Mac + 重插 USB 通常能解决

---

## 总结

- **MVP 阶段**：QuickTime 多窗口 + 4 台 iPhone USB + 手动操作。免费、零风控信号。
- **Phase 2 自动化**：才考虑 Apple Dev 账号 + WDA + tidevice。
- **scrcpy 留着备用**：万一你改 Android 路线立刻能用。
