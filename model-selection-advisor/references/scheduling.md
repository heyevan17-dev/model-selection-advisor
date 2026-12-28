# 定时提醒 · 自包含提示词

## v0.19：周更必须出原生可视卡片（2026-12-28 用户 P0）

每周速览的统一形式是 **`show_widget` 渲染的 `references/weekly-update.widget.html` 原生卡片**。2026-12-28 另一台电脑截图显示：运行模型是 **Hy4.1 flash** 时只输出了一篇很长的“来源核验 / 19 款基线”文字，没有出现卡片；本机已验证 **DeepSeek-V4.1-Flash** 调用 `show_widget` 成功并在定时任务里显示卡片。详见 `references/runtime-compatibility.md`。

- 开始周更前确认工具列表有 `show_widget`；建议用户在 **DeepSeek-V4.1-Flash** 下运行周更（不要擅自改模型设置）。旧任务如果用的是其他模型且没有卡片，让用户切到 DeepSeek-V4.1-Flash 再跑；不要假装已经出卡。
- 采集和填表完成后，**先调用 `show_widget` 出完整卡片，再写正文**。卡片调用成功后正文最多 2–3 句结论，**不重抄卡片内容、不贴来源核验状态、不列 19 款官方全名单、不贴 URL 清单或采集日志**。
- 如果当前会话没有 `show_widget`，或调用失败/报错：只说明“当前会话没有成功渲染周更卡片，请切到 DeepSeek-V4.1-Flash 重试”并停止。**禁止用长篇文章、Markdown 清单、HTML 代码块代替卡片。**
- 当前 WorkBuddy 的可视化说明工具是 `widget_guidelines`（旧版叫 `read_me`）；工具列表显示哪个就用哪个，不要因为找不到旧名就放弃 `show_widget`。

## v0.18 周更必须现场采集（2026-12-28；取代“只读周包”）

周更的每个触发必须走 `references/weekly-collection-protocol.md`，先运行
`python3 scripts/weekly_collect.py --date <YYYY-MM-DD>`，抓 WorkBuddy 官方 Model/Changelog/定价/积分
与条件可用 v3/config，落盘 `<stateDir>/weekly-snapshots/<date>.json`；再用搜索找上一周新发布并填
`releaseCandidates`（只记有原文 URL+日期的）；最后生成周更卡。**旧 weekly-pack 的 changes:[] 不能当
“没有新发布”的证据**，也不许只读旧副本。来源失败/partial 就写“本周无法核验”。


## 周更 = 模型动态页，不是推荐卡（2026-12-25 用户 P1）

每周推送要比日常推荐卡**更完整、更全面**，像一个“大模型介绍页”，按类别分板块卡片：
视频模型 / 图片模型 / 数据分析 / 写作 / 编程 / 长文。内容必须包括：
最近发布了哪些模型、已经能用在哪些平台、哪些可以试。**不要再用日常选型卡那种单首选布局。**

**WorkBuddy `show_widget` 宿主主题契约（2026-12-25 查到）**：第一次使用先调用 `widget_guidelines(modules=["mockup"])`（旧名 `read_me`）；不能写死色值/渐变/阴影/字体，必须用宿主变量：
`var(--font-sans)`、`var(--foreground)`、`var(--muted-foreground)`、`var(--background)`、`var(--card)`、`var(--card-foreground)`、
`var(--muted)`、`var(--border)`、`var(--status-info)`、`var(--status-info-surface)`、`var(--border-radius-lg)` 等；
不要自造颜色变量。`weekly-update.widget.html` 已是 v0.16 主题变量版。若模型自定义配色/渐变，会被宿主主题规则逼成黑白，
不要再这样做。生成前不用先读代码，但输出要保留 CSS 变量原样，不得改成 `#132445` 或 `var(--foreground)` 背景块。

**周更页面不要评分（2026-12-25 用户 P2）**：不出现任何分数、百分比、排名、名次、评测缩写；
不要写“43 分、43.4、综合分、公开评分、能打多少分”。只用普通人话：“适合日常写作、能看图看视频、够用、
你没见过的新变化未核到”。价格倍率可以写，但用“不扣积分 / 花多少积分”说清楚。把数字成绩换成能力描述。


- 必须用 `show_widget` 渲染 `references/weekly-update.widget.html`（专用周更版式，不是
  `selection-card.widget.html`，也不要套 msa 选型卡）。
- 顶端：一句话本周最值得知道的事 + 2–3 句人话。
- 「最近发布」：每条写模型名、日期、能做什么、**在哪能用到**（平台 / 套餐）、能不能试；
  没有新发布就写“本周暂无已核实的新发布”。没核到写未核到，不编。
- 「按类别看」：六类卡片（图片模型、视频模型、数据分析、写作/资料、编程、长文）都要有；
  每类写清例子 + “可以试：X”；没有数据就写 “未核到”，不要硬凑名字。
- 「本周可以试试」：最多 3 条，带花费；这是信息和试玩建议，**不是叫用户换主选**。
- 不能回到“本周不用换 + 0 条变化”的极短卡；那太像推荐卡、不够当介绍页。即使没变化，也按
  页面结构把六类都列出来，说明哪些维持、哪些未核到。
- **周更先按 weekly-collection-protocol 现场采集，再和上次成功快照对比**；catalog 是 12-25 的底账，release date 缺，不能当 fresh 源。新模型/优惠不自动换主推。
- 只推荐不改设置。上次没看成功，就把漏掉的变化放最前（last-seen 规则）。

先问：你希望星期几、几点、用哪个时区？默认建议周一 09:00（Asia/Shanghai）。
把用户的范围（平台 / 国内或国际、套餐、渠道、关注场景）和时区写进提示词。
用户明确确认时间且宿主有定时任务工具时，可以代用户创建 / 修改；没有工具或用户没确认时
给可粘贴提示词让用户自己设置。不能假称已创建或已修改。

有宿主工具且用户已确认时可创建；否则复制下面这整段到宿主的「定时任务」中：

```text
每次定时触发，运行一次「模型选型参谋」每周模型速览。
范围：<平台 / 国内或国际 / 套餐 / 渠道 / 关注场景>。

请用 model-selection-advisor 技能，按 references/weekly-collection-protocol.md 和 weekly-source-registry.json 做：
1) 先运行 python3 scripts/weekly_collect.py --date <YYYY-MM-DD>，现场抓 WorkBuddy 官方 Model 文档、Changelog、定价、Credits、v3/config。
   落到 <stateDir>/weekly-snapshots/<date>.json（带 fetchedAt/URL/sha256/lastUpdated）。
2) 用可用的搜索/网页阅读查上一周（周一 00:00 到周日 23:59，Asia/Shanghai）的新发布；只看有官方原文 URL+日期的记录，填 snapshot 的
   releaseCandidates（name,date,maker,sourceUrl,sourceType,whatItDoes,availability,canTry,status）。
   “WorkBuddy 已上架/能用”只认官方页和用户界面；外部公告只能说已发布，不能当作 WorkBuddy 可用。
   传闻/即将发布不算。
3) 读 snapshot 的 addedOfficialModels / removedOfficialModels / modelListChanged / changelogRecent。
   没有新模型也要看这份现场快照，不能看旧 weekly-pack 的 changes:[] 就说“无新发布”。
   任一来源失败或 collectionStatus=partial → 对应写“本周无法核验/未核到”，不能写“无新发布”。
4) 最重要：用 show_widget 渲染 references/weekly-update.widget.html 的「每周模型速览」原生卡片。
   优先使用 DeepSeek-V4.1-Flash（已验证能出卡）；如果当前没有 show_widget 或调用失败，不要写长报告，只说明需要切换到 DeepSeek-V4.1-Flash 重试。
   卡片包含最近发布、六类（图片模型/视频模型/数据分析/写作·资料/编程/长文）、本周可以试试；整页不要分数/百分比/排名。
   卡片成功后再写最多 2–3 句摘要；不要在正文重复贴「来源核验状态」「19 款官方基线」「来源 URL 清单」或采集日志。
5) 成功后只更新 <stateDir>/last-seen.json 的 lastSeenAt/lastSnapshotDate/lastSnapshotFile；
   weekly-pack.json 是旧手工数据，不要改。不要改任何设置。
```

如果宿主没有定时任务能力：明确说下次打开时把变化置顶，并给用户上面这段提示自行保存。

更改时间、关注项、暂停或停止：让用户在宿主自己的定时任务列表里编辑 / 停用；
不要声称已改。暂停 / 停止后不再主动提醒；重新开启前要先确认当前 packVersion。
没有定时能力的宿主：每次会话开始时看 `<stateDir>/last-seen.json` 的 lastSnapshotDate 与最新 snapshot；
有更新就把变化放最前。不再用旧 weekly-pack 的 changes 判定。

`<stateDir>/last-seen.json` 的用途：保存上次成功采集。`lastSnapshotDate` + `lastSnapshotFile` 是 v0.18 的
新鲜度依据；旧 lastSeenPackVersion 只作遗留字段。没有上次快照就说明无上次版本；不得编造变化。
