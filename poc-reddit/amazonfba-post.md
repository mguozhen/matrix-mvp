# r/AmazonFBA 推广帖草稿

> ⚠️ **高风险提示**：r/AmazonFBA 240k+ 成员，**严格反 self-promotion**。AutoMod + 人工 mod 双重审。vocAiInc 公司账号发自家工具，**被秒删 + shadowban 概率 95%**。
>
> 如果硬要发，至少要：
> 1. 不要用 "I built / Check out / Try this" 等典型营销词
> 2. 标题伪装成"问题/分享"，不是"产品"
> 3. 链接拆开（不带 https://）
> 4. 不要在 24h 内连发多个 sub
> 5. 准备好账号被烧（vocAiInc 烧了就不能再用了）

---

## 标题（选 1 个）

**A · 经验帖型（推荐）**
> Spent the last month manually reading competitor reviews to find product improvement ideas. Built an open-source MCP tool to automate it — sharing in case it helps anyone

**B · 提问帖型**
> How are you guys analyzing competitor reviews for product improvements? I built a free tool that does this end-to-end with AI

**C · 工具帖型（最易被秒删）**
> [Open-Source] Review Analyzer for FBA sellers — paste an ASIN, get sentiment + pain points + copy-ready listing improvements

---

## 正文（Markdown，~400 词）

```
Fellow sellers,

I run a few products and was spending ~6 hours/week manually reading the top 500 reviews on competitor ASINs trying to extract:
- What customers consistently complain about
- What they wish the product had
- Which phrases I should steal for my listing copy

Last month I built an open-source tool to automate this. Sharing here because I figured other FBA sellers might find it useful — and I want feedback on what to add next.

**What it does**

Paste an ASIN → it fetches reviews from Shulex's free public API (100 calls/month, no credit card), runs sentiment + pain-point analysis, and spits out a black-gold HTML dashboard with:
- Top 5 pain points (ranked by frequency × severity)
- "Listing improvement" suggestions — sentences I can paste straight into bullets / A+ content
- Sentiment breakdown by feature mentioned (durability / size / fit / etc.)

It's an MCP server, so any AI agent (Claude / Cursor / Cline) can call it as a tool. If you're not using agents, there's a one-line CLI:

bash voc.sh B08N5WRWNW --limit 200

**Stack**
- Python + uvx (one-line install: uvx voc-amazon-reviews-mcp)
- Shulex VOC API for review data (10 markets supported)
- Optional Claude API for the listing-improvement step
- MIT license

**Disclosure**
I'm part of the Shulex VOC team — the OpenAPI is theirs. The tool wrapping it is open-source and free. I built this because I wanted an MCP-native interface for myself, then figured the code might as well be shared.

**Limitations I haven't fixed yet**
- Only Amazon (no Walmart / Etsy yet)
- Pain-point taxonomy is generic 8-category — I'd love category-specific ones for kitchen, beauty, supplements, etc.
- HTML dashboard is single-file, no auth — fine for local but bad for sharing

**Looking for feedback on**
- Other data sources you'd want supported
- Pain-point categories specific to your category
- Whether the "listing improvement" suggestions are actually copy-pasteable

GitHub: github.com/mguozhen/voc-amazon-reviews

Happy to answer anything.
```

---

## 选哪个 sub 最不容易被删（备选）

| Sub | 成员数 | 反 SP 严格度 | 推荐 |
|---|---|---|---|
| **r/AmazonFBA** | 240k | ⭐⭐⭐⭐⭐ 最严 | 你指定的，但风险高 |
| r/FulfillmentByAmazon | 120k | ⭐⭐⭐⭐ | 备选 |
| r/AmazonSeller | 200k | ⭐⭐⭐⭐ | 备选 |
| r/AmazonSellerCommunity | 30k | ⭐⭐ | **最容易过** |
| r/Entrepreneur | 4M | ⭐⭐⭐ | 跨领域 |
| r/SideProject | 200k | ⭐ | **昨天的备选，最友好** |

**建议**：先发 r/SideProject（友好），看 vocAiInc 是否会被反检测。如果在那里被 mod 删了，那 r/AmazonFBA 100% 不会过。如果在 r/SideProject 没事，再用同样套路发到 r/AmazonSellerCommunity。
