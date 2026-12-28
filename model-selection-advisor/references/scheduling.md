# 定时提醒 · 自包含提示词

## v0.23：自动任务必须显式调用本技能；三张卡固定模板直出（2026-12-28）

WorkBuddy **只在会话模型调用 `show_widget` 时**才会在对话里渲染原生卡片；Skill 无法绕过这一步直接向对话注入 UI。v0.20 的浏览器打开方式已取消；v0.21 的“脚本生成完整载荷、模型转发”也移除——那没有解决模型是否调用工具，只增加了额外步骤。v0.22 采用更直接的路径：

**自动任务硬要求（v0.23）**：WorkBuddy 的定时任务不会自动继承当前对话的技能上下文。下面可粘贴 prompt 的**第一句必须点名技能**：“请使用 model-selection-advisor 技能（Skill）完成本次「模型选型参谋」每周模型速览；先读 references/scheduling.md、references/card-protocol.md 和 references/weekly-collection-protocol.md。”不要只写“每周出速览”“运行 weekly_collect.py”或“按模板出周更”。创建或修改任务后要读回 prompt，确认包含技能名。

1. 先按 `references/weekly-collection-protocol.md` 现场采集并核对事实，落 `<stateDir>/weekly-snapshots/<date>.json`。
2. 复制 `references/weekly-update.widget.html` 固定模板，只用 snapshot 已核实的发布、可用性和类别内容替换 `{{...}}`。保留 class、结构、固定栏目和字段顺序；配色/字体可按宿主主题适配；不留占位符。
3. **直接调用 `show_widget`**（参数格式见 `references/card-protocol.md`）：`title="每周模型速览_<YYYY-MM-DD>"`、`widget_code=<填好的 HTML 片段>`、`loading_messages="正在整理本周模型速览…"`。`loading_messages` 是一个字符串，不是数组。
4. 没有 `show_widget`、调用失败或模板无法填完整：明确告诉用户“当前会话无法渲染原生卡片”并停止，**不用浏览器、文字清单、Markdown 伪卡片或 HTML 代码块替代**。
5. 卡片渲染成功后，最终回复最多 2 句；不重抄卡片全文、不贴 19 款全名单或采集日志。

**一致性边界**：三张卡都共用结构固定、来源固定的模板；模型只负责填当轮事实和调用工具。日用推荐还有 `rank_workbuddy.py` 的确定性排序，保证同包版本、同场景/档位的推荐在所有机器一致。宿主层面的工具调用仍由会话模型发起。

## v0.18 起的现场采集（继续有效）

周更的每个触发必须走 `references/weekly-collection-protocol.md`：先运行
`python3 scripts/weekly_collect.py --date <YYYY-MM-DD>`，抓 WorkBuddy 官方 Model/Changelog/定价/积分
与条件可用的 v3/config，落盘 `<stateDir>/weekly-snapshots/<date>.json`；再用搜索找上一周新发布并填
`releaseCandidates`（只记有原文 URL+日期的）；最后按 `weekly-update.widget.html` 填好并调用 `show_widget`。
**旧 weekly-pack 的 changes:[] 不能当“没有新发布”的证据**，也不许只读旧副本。来源失败/partial 就写
“本周无法完整核验”，绝不能说“本周没有新发布”。

## 周更 = 模型动态内容，不是日常选型卡（2026-12-25 用户 P1）

每周速览内容比日常推荐更完整，但**展示结构固定**：

- 顶端：覆盖周期、采集日期，加一句本周最值得知道的事 + 两三句说明。
- 「最近发布」每条写模型名、日期、能做什么、**在哪能用到**（平台 / 套餐）、能不能试；最多 8 条。
  没有新发布写“本周暂无已核实的新发布”。来源失败或没搜成写“本周无法完整核验”。不编。
- 「按类别看」六类（图片、视频、数据分析、写作·资料、编程、长文）；没有数据就写“未核到”，不要硬凑名字。WorkBuddy 没有直接生图/生视频入口时，不承诺平台内出图。
- 「本周可以试试」最多 3 条，带花费；这是试玩建议，不是叫用户换主选。没有合适条目时写“本周先不用折腾”，不编造。
- **不要评分/分数/百分比/排名**。价格倍率用“不扣积分 / 0.xx 倍 / 未核到”说。
- 先按 weekly-collection-protocol 现场采集，再和上次成功快照对比；catalog 是 12-25 的底账，不能当 fresh 源。新模型/优惠不自动换主推。
- 只推荐不改设置。上次没看成功，就把漏掉的变化放最前。

**周更内容清单**：标题与摘要；最近发布（模型名、日期、能做什么、在哪用、能不能试）；六类用途（图片、视频、数据分析、写作·资料、编程、长文）；本周可以试试；一句话来源说明。所有值只来自本次 snapshot 与已核检索；没有已核实发布写“本周暂无已核实的新发布”，来源失败写“本周无法完整核验”。正文中的文字要作为纯文本放进 HTML，不写分数/百分比/排名。

先问：你希望星期几、几点、用哪个时区？默认建议周一 09:00（Asia/Shanghai）。
把用户的范围（平台 / 国内或国际、套餐、渠道、关注场景）和时区写进提示词。
用户明确确认时间且宿主有定时任务工具时，可以代用户创建 / 修改；没有工具或用户没确认时
给可粘贴提示词让用户自己设置。不能假称已创建或已修改。

有宿主工具且用户已确认时可创建；否则复制下面这整段到宿主的「定时任务」中：

```text
请使用 model-selection-advisor 技能（Skill）完成本次「模型选型参谋」每周模型速览；先读 references/scheduling.md、references/card-protocol.md 和 references/weekly-collection-protocol.md。
范围：<平台 / 国内或国际 / 套餐 / 渠道 / 关注场景>。

每次定时触发都要先加载并使用 model-selection-advisor 技能，按 references/weekly-collection-protocol.md 和 weekly-source-registry.json 做：
1) 先运行 python3 scripts/weekly_collect.py --date <YYYY-MM-DD>，现场抓 WorkBuddy 官方 Model 文档、Changelog、定价、Credits、v3/config。
   落到 <stateDir>/weekly-snapshots/<date>.json（带 fetchedAt/URL/sha256/lastUpdated）。
2) 用可用的搜索/网页阅读查上一周（周一 00:00 到周日 23:59，Asia/Shanghai）的新发布；只看有官方原文 URL+日期的记录，填 snapshot 的
   releaseCandidates（name,date,maker,sourceUrl,sourceType,whatItDoes,availability,canTry,status）。
   “WorkBuddy 已上架/能用”只认官方页和用户界面；外部公告只能说已发布，不能当作 WorkBuddy 可用。传闻/即将发布不算。
3) 读 snapshot 的 addedOfficialModels / removedOfficialModels / modelListChanged / changelogRecent。
   没有新模型也要看这份现场快照，不能看旧 weekly-pack 的 changes:[] 就说“无新发布”。
   任一来源失败或 collectionStatus=partial → 按无法完整核验处理，不能写“无新发布”。
4) 按 references/card-protocol.md，复制 references/weekly-update.widget.html 固定模板，
   用 snapshot 的已核事实替换全部 {{...}}，然后直接调用 show_widget（不要把模板交给其他工具）。
   不要用浏览器打开本地文件，不要用长报告或 Markdown 伪卡片替代。卡片渲染成功后只回复最多 2 句。
5) 成功后只更新 <stateDir>/last-seen.json 的 lastSeenAt/lastSnapshotDate/lastSnapshotFile；
   weekly-pack.json 是旧手工数据，不要改。不要改任何设置。
```

如果宿主没有定时任务能力：明确说下次打开时把变化置顶，并给用户上面这段提示自行保存。

更改时间、关注项、暂停或停止：让用户在宿主自己的定时任务列表里编辑 / 停用；
不要声称已改。暂停 / 停止后不再主动提醒；重新开启前要先确认当前 packVersion。
没有定时能力的宿主：每次会话开始时看 `<stateDir>/last-seen.json` 的 lastSnapshotDate 与最新 snapshot；
有更新就把变化放最前。不再用旧 weekly-pack 的 changes 判定。

`<stateDir>/last-seen.json` 的用途：保存上次成功采集。`lastSnapshotDate` + `lastSnapshotFile` 是 v0.18 起的
新鲜度依据；旧 lastSeenPackVersion 只作遗留字段。没有上次快照就说明无上次版本；不得编造变化。
