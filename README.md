

# Tech Market AI Radar

一个面向 Codex 的热点情报采集 Skill，用来收集、核验、去重、排序并总结科技、股票、AI、芯片、软件、互联网平台、宏观政策等领域的全网热点信息。

它不是简单的新闻搬运工具，而是一个“情报雷达”：要求每条重要信息尽量带上来源链接、发布时间、可信度、影响判断和不确定性说明，适合用于 AI 行业日报、科技新闻简报、投资观察、公众号选题和市场监控。

## 特性

- 覆盖科技、AI、股票、上市公司、芯片、软件、政策、融资并购等主题
- 默认收集过去 24 小时的全球热点，重点关注中国和美国市场
- 优先使用公司公告、监管文件、交易所公告、研究报告、官方博客等一手来源
- 对市场敏感信息要求更高的核验标准
- 支持按可信度、影响力、时效性、新颖度和关注度排序
- 内置新闻条目 JSON 结构，方便后续自动化处理
- 附带 `rank_news_items.py` 脚本，可对采集结果进行去重、打分和 Markdown/JSON 输出
- 输出中文简报，并明确区分事实、分析和待确认信息

## 适合场景

- 每天生成一份科技、AI、股票热点日报
- 为公众号、小红书、视频号寻找科技和 AI 选题
- 追踪 OpenAI、Anthropic、Google、Meta、NVIDIA、微软、苹果、特斯拉等公司的动态
- 观察 AI 芯片、云计算、SaaS、模型发布、监管政策和产业链变化
- 汇总市场异动、财报、并购、IPO、回购、监管处罚等上市公司新闻
- 在写文章或做投资研究前，快速建立当天信息地图

## 项目结构

```text
tech-market-ai-radar/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── output-formats.md
│   └── source-playbook.md
└── scripts/
    └── rank_news_items.py
```

## 安装

将本目录复制到 Codex skills 目录下：

Windows:

```powershell
Copy-Item -Recurse .\tech-market-ai-radar $env:USERPROFILE\.codex\skills\
```

macOS / Linux:

```bash
cp -R ./tech-market-ai-radar ~/.codex/skills/
```

重启 Codex 后，Skill 会被自动发现。

## 快速使用

安装后，可以直接向 Codex 提问：

```text
用 tech-market-ai-radar 收集过去 24 小时全球 AI、科技股和芯片行业热点，输出中文简报，附来源和影响判断。
```

也可以更具体：

```text
收集今天美股 AI 概念股相关的重要新闻，重点看 NVIDIA、Microsoft、AMD、Broadcom 和台积电，按市场影响排序。
```

```text
帮我找过去 24 小时最适合写公众号的 AI 产业选题，要求每个选题给出事实依据、爆点、写作角度和风险点。
```

```text
追踪今天中国大模型、算力、机器人和 AI 应用方向的热点新闻，去重后给我 10 条最值得关注的。
```

## 输出示例

```markdown
时间范围：2026-06-02 10:00 到 2026-06-03 10:00（Asia/Shanghai）

## 一句话总览
过去 24 小时，AI 热点集中在模型能力升级、算力供给和大型科技公司的资本开支预期。市场端更关注 AI 基础设施是否继续支撑芯片、云计算和电力链条的估值。

## Top Stories
1. **某公司发布新一代 AI 模型** `AI` `high`
   - 事实：公司在官方博客发布新模型，并公布能力、接口和可用范围。
   - 为什么重要：可能改变开发者工具链和企业 AI 应用落地节奏。
   - 可信度：primary
   - 来源：[Company Blog](https://example.com)

## 股票/公司观察
- **NVDA**：市场继续关注 AI 芯片需求和供应链扩产。影响偏正面，但需结合最新财报和供应链数据确认。

## Watchlist
- 某监管政策仍处于征求意见阶段，尚未形成正式规则。

信息用途：仅作信息整理，不构成投资建议。
```

## 新闻条目格式

采集到的新闻可以整理为以下 JSON 结构，再交给脚本排序：

```json
{
  "title": "short event title",
  "summary": "one or two sentence factual summary",
  "url": "https://source.example/article",
  "source": "source name",
  "published_at": "2026-06-03T09:30:00+08:00",
  "category": "AI | stocks | chips | software | policy | macro | funding | product",
  "region": "US | CN | EU | global",
  "tickers": ["NVDA", "MSFT"],
  "credibility": "primary | high | medium | low",
  "impact": "high | medium | low",
  "novelty": "high | medium | low",
  "attention": "high | medium | low",
  "event_key": "optional stable dedupe key"
}
```

## 使用排序脚本

`scripts/rank_news_items.py` 只依赖 Python 标准库。支持以下常用参数：
- `--format`：输出格式，可选 `markdown` 或 `json`（默认 `markdown`）
- `--limit`：返回条目数量上限（默认 `20`）
- `--now`：指定 ISO 格式时间戳用于时效性打分（默认系统 UTC 时间）

输入 JSON 数组：

```bash
python scripts/rank_news_items.py items.json --format markdown --limit 15
```

输入 JSONL：

```bash
python scripts/rank_news_items.py items.jsonl --format json --limit 20
```

从标准输入读取：

```bash
cat items.json | python scripts/rank_news_items.py - --format markdown
```

脚本会：

- 根据 `event_key` 或标题进行去重
- 按可信度、影响力、时效性、新颖度、关注度进行打分
- 优先展示高影响、高可信、较新的信息
- 输出 Markdown 或 JSON

## 信息源原则

优先级从高到低：

1. 公司官方公告、投资者关系页面、财报、技术报告、模型卡、监管文件、交易所公告
2. Reuters、Bloomberg、Financial Times、Wall Street Journal、CNBC、The Information、TechCrunch、MIT Technology Review 等可信媒体
3. 行业媒体、分析师摘要、专业博客、会议纪要
4. 社交媒体、论坛、截图、聚合页，只作为线索，不直接当作事实

对于股票和市场相关内容，建议至少使用一个一手来源，或两个相互独立的高可信来源进行交叉验证。

## 注意事项

- 本 Skill 依赖 Codex 可用的实时搜索或浏览能力来获取最新信息
- 它不会替代专业投研、财务顾问或法律意见
- 涉及股价、财报、政策和监管信息时，应优先核验原始文件
- 输出中的市场影响分析仅供信息整理，不构成投资建议
