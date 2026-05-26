# r/SideProject 帖子草稿

> 目标 sub: **r/SideProject**（friendly, 鼓励 launch open-source projects）
> 账号：vocAiInc
> 风险：账号是公司名（vocAiInc），mod 看到 GitHub 上 Shulex VOC 关联会怀疑商业推广 → 通过 **disclosure** 缓解
> 帖子类型：**Text Post**（不发链接帖，链接放正文，避免新号链接被秒删）

---

## 标题（3 选 1）

**A · 推荐**
> I built an open-source MCP server that turns any Amazon ASIN into a "voice-of-customer" dashboard (sentiment + pain points + listing fixes)

**B · 短而硬**
> Review Analyzer — drop in an Amazon ASIN, get a black-gold VOC dashboard. Open-source, MCP-native.

**C · 提问体**
> [Show] I made an open-source MCP server for Amazon review analysis. What would you add?

---

## 正文（Markdown）

```
Hi r/SideProject 👋

I've been hacking on **Review Analyzer** for the past few weeks — an open-source MCP server that lets any AI agent (Claude / Cursor / Cline) run voice-of-customer analysis on Amazon products in one prompt.

**Disclosure first:** I work with the Shulex VOC team — Shulex's OpenAPI is what powers the review-fetching layer. This tool is open-source (MIT) and free to use, but I want to be upfront about the connection before going further.

## What it does
Two inputs, three outputs:

**Inputs**
- An Amazon ASIN (auto-fetches from 10 markets via Shulex VOC OpenAPI, free 100 calls/month)
- Or any review CSV (Helium 10 export, eBay scrape, Shopify, custom — fuzzy column detection)

**Outputs**
- Markdown VOC report
- Structured JSON (for piping into downstream agents)
- Standalone black-gold HTML dashboard with sentiment + pain points + listing improvement suggestions

## Why I built it
I kept asking Claude things like "summarize the complaints in B08N5WRWNW reviews" and got hallucinations. I wanted:
1. **Real data** — fetched from a real source, not invented
2. **Agent-callable** — works as MCP tool, no UI gymnastics
3. **Copy-ready output** — listing improvements I can paste straight into Seller Central

## Stack
- Python + `uvx` (one-line install — `uvx voc-amazon-reviews-mcp`)
- 6 MCP tools: `fetch_reviews`, `analyze_csv`, `analyze_reviews`, `voc_full`, `extract_listing_improvements`, `render_dashboard`
- Optional Anthropic API for the listing-improvement step (others work without)
- MIT license, runs locally or on Smithery cloud

## Try it
**GitHub:** github.com/mguozhen/voc-amazon-reviews
**Demo dashboard:** in the README

I'd love feedback — especially:
- Other review sources you wish were supported (Walmart? Etsy?)
- Pain-point taxonomies you'd find useful (currently using a generic 8-category model)
- MCP integration weirdness with your favorite agent

Happy to answer anything.
```

---

## 风险评估

| 风险 | 缓解 |
|---|---|
| `vocAiInc` 账号被识别成 spam | **Disclosure 段落**（第二段直接说明商业关联），Reddit 接受 disclosed self-promotion |
| 标题被识别成 launch ad | r/SideProject 文化就是 launch，不忌讳 |
| 链接被 AutoMod 删 | 链接放正文非完整 URL（`github.com/mguozhen/voc-amazon-reviews` 不带 https），降低自动删除概率 |
| Karma 不够 | 账号已活跃在 r/AiForSmallBusiness 等 sub，Karma >=10 应该够 r/SideProject |
| 被 mod 怀疑商业推广 | Disclosure + MIT 开源 + 实际可用代码 = 标准 launch |

---

## PoC 策略：先 r/test 再 r/SideProject

技术验证应该走两阶段：
1. **r/test**：发一条"This is a test post"，验证 Appium 流程能跑通（不烧账号信誉）
2. **r/SideProject**：流程跑通后，发上面这个真实内容（一周内最多发一次同主题，避免被反复 ban）
