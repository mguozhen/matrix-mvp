# Reddit 浏览器矩阵选型 · AdsPower vs Dolphin Anty vs GoLogin

> 一句话结论：**MVP 阶段选 Dolphin Anty 免费档**（10 profile 免费），跑通后再付费升级到 AdsPower。GoLogin 不推荐（贵且没明显优势）。

---

## 三家对比

| 维度 | **Dolphin Anty** ⭐ | **AdsPower** | GoLogin |
|---|---|---|---|
| 免费档 | ✅ **10 profile 免费** | ❌ 无（仅 5 天试用） | ❌ 无（仅 7 天试用） |
| Pro 月付（10 profile） | $89/月 起 | **$54/月** | $49/月 |
| Pro 月付（30 profile） | $159 | $99 | $99 |
| Pro 月付（100 profile） | $429 | $199 | $199 |
| 反指纹强度 | ★★★★☆ | ★★★★★ | ★★★☆☆ |
| Mac 客户端 | ✅ | ✅ | ✅ |
| API（自动化） | ✅ Local API | ✅ Local + Cloud API | ✅ |
| 团队协作（多人） | $159+ | $99+ | $49+ |
| 中文支持 / 客服 | 部分中文 | 中文友好（团队在深圳） | 英文为主 |
| 数据云同步 | ✅ | ✅（默认开） | ✅ |
| 内置代理管理 | ✅ | ✅ | ✅ |
| Playwright/Puppeteer 兼容 | ✅ 官方 docs | ✅ 官方 docs | ✅ |
| Reddit/IG/X 实测稳定性 | ★★★★ | ★★★★★ | ★★★ |
| 国内访问 | 需 VPN | 直连可用 | 需 VPN |

---

## 推荐路径

**Phase 1（MVP · 10 profile）→ Dolphin Anty 免费档**
- 完全免费，10 个 profile 够 Reddit 矩阵起步
- 反指纹够用，过 Reddit 风控没问题
- **省下 $54/月 × 3 = $162** 加到内容预算
- 注册：https://dolphin-anty.com → 邮箱注册 → 装 Mac 客户端

**Phase 2（扩到 30+ profile · 跑通后）→ AdsPower Pro $99/月**
- 反指纹最强、API 最完善、中文客服响应快
- 跑出变现信号再付费，避免提前下注

**为什么不选 GoLogin**
- $49/月 起步看起来便宜，但 10 profile 档功能阉割（无 Local API、无团队协作）
- 跨境团队实际口碑不如 AdsPower 和 Dolphin Anty
- 没有免费档可试水

---

## 立刻执行

**Step 1**：访问 https://dolphin-anty.com
**Step 2**：邮箱注册（用你的工作邮箱，**不是**矩阵号要用的邮箱）
**Step 3**：下载 Mac 客户端（约 200MB）
**Step 4**：登录后会看到"Free 10 profiles"额度
**Step 5**：保留这一步，等 LLC 注册 + 922 S5 代理到位后再批量建 profile

**不要现在就创建 10 个 profile** —— 等代理 IP 到位再创建，否则 profile 默认绑你本机 IP，后期换 IP 风险高。

---

## 配合 922 S5 代理的接入步骤（参考）

1. 922 S5 后台 → 购买美国 sticky IP 套餐 → 拿到 10 个 `host:port:user:pwd` 凭证
2. Dolphin Anty → New Profile → Proxy → 粘贴 `socks5://user:pwd@host:port`
3. 验证：profile 打开后访问 `https://ipinfo.io` → 应显示美国 IP 且 ISP 是住宅
4. **每个 profile 绑一个固定 IP**，不要让 IP 漂移（Reddit 关联封号最大原因）

---

## 风险提示

- **不要在同一个 profile 切换 IP** → 立即触发风控
- **不要复制 profile** → fingerprint 重复 = Reddit 聚类封号
- **profile 第一次启动后给浏览器留 1-2 小时"晾"时间**再注册账号 → 模拟真实用户首次启动行为
- **不要在 profile 里登录你的真实 Google/邮箱账号** → 跨账号关联是 Reddit 风控最常用手段
