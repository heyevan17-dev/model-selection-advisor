# 定时提醒 · 自包含提示词

## v0.21：对话内原生卡，模型只转交固定载荷（2026-12-28）

WorkBuddy **只在会话模型调用 `show_widget` 时**才会在对话里渲染原生卡片；Skill 无法绕过这一步直接向对话注入 UI。v0.20 的“本地 HTML + 浏览器打开”不是用户要的形式，已取消。

v0.21 把**样式与渲染内容**完全前置到脚本；模型只做内容 JSON 和工具转交：

1. 模型只写结构化内容 JSON：`<stateDir>/weekly-data-<date>.json`，键见 `references/weekly-card-data.example.json`。
2. 运行 `python3 scripts/weekly_card.py --data <stateDir>/weekly-data-<date>.json`。脚本用固定模板 `references/weekly-widget.template.html` 生成 `<stateDir>/weekly-cards/weekly-widget-<date>.json`（以及 latest），其中 `title`、`widget_code`、`loading_messages` 已是可直接调用的完整载荷。
3. **在同一轮调用 `show_widget`，把载荷中的 `title`、`widget_code`、`loading_messages` 原样传入。** 不修改 `widget_code`，不自行写 HTML/CSS；不使用浏览器、不把 HTML 存成文件卡替代、不把周更写成长篇报告。
4. 如果 JSON 校验失败，按报错改 JSON 再运行脚本。若当前宿主没有 `show_widget` 或调用失败：明确告诉用户“当前会话无法渲染原生卡片”并停止，**不要用浏览器、文字清单、Markdown 伪卡片或 HTML 代码块替代**。
5. 卡片渲染成功后，最终回复最多 2 句；不重抄卡片全文、不贴 19 款全名单或采集日志。

**一致性保证**：卡片模板、CSS、字段顺序、转义与最终 `widget_code` 都在脚本中固定；不同模型只提供文字内容并转交同一个载荷，**不再由模型决定卡片样式**。宿主限制是：若模型完全不调用 `show_widget`，任何 Skill 都无法在对话里强制插入卡片；遇到这种情况必须明说无法渲染，绝不自作主张换版式。

## v0.18 起的现场采集（继续有效）

周更的每个触发必须走 `references/weekly-collection-protocol.md`：先运行
`python3 scripts/weekly_collect.py --date <YYYY-MM-DD>`，抓 WorkBuddy 官方 Model/Changelog/定价/积分
与条件可用的 v3/config，落盘 `<stateDir>/weekly-snapshots/<date>.json`；再用搜索找上一周新发布并填
`releaseCandidates`（只记有原文 URL+日期的）；最后写成内容 JSON 并运行 `weekly_card.py`。
**旧 weekly-pack 的 changes:[] 不能当“没有新发布”的证据**，也不许只读旧副本。来源失败/partial 就写
“本周无法完整核验”，绝不能说“本周没有新发布”。

## 周更 = 模型动态内容，不是日常选型卡（2026-12-25 用户 P1）

每周速览内容比日常推荐更完整，但**展示结构固定**：

- 顶端：覆盖周期、采集日期，加一句本周最值得知道的事 + 两三句说明。
- 「最近发布」每条写模型名、日期、能做什么、**在哪能用到**（平台 / 套餐）、能不能试；最多 8 条。
  没有新发布写“本周暂无已核实的新发布”。来源失败或没搜成写“本周无法完整核验”。不编。
- 「按类别看」六类（图片、视频、数据分析、写作·资料、编程、长文）；没有数据就写“未核到”，不要硬凑名字。WorkBuddy 没有直接生图/生视频入口时，不承诺平台内出图。
- 「本周可以试试」最多 3 条，带花费；这是试玩建议，不是叫用户换主选。没有合适条目时脚本会显示固定提示。
- **不要评分/分数/百分比/排名**。价格倍率用“不扣积分 / 0.xx 倍 / 未核到”说。
- 先按 weekly-collection-protocol 现场采集，再和上次成功快照对比；catalog 是 12-25 的底账，不能当 fresh 源。新模型/优惠不自动换主推。
- 只推荐不改设置。上次没看成功，就把漏掉的变化放最前。

**内容 JSON 的最小结构**（完整示例见 `references/weekly-card-data.example.json`）：

```json
{
  "date": "YYYY-MM-DD", "periodStart": "YYYY-MM-DD", "periodEnd": "YYYY-MM-DD",
  "headline": "一句话结论", "summary": "两三句说明",
  "releasesStatus": "confirmed | none | unverified",
  "releases": [{"name":"...", "date":"YYYY-MM-DD", "what":"...", "record":"...", "where":"...", "canTry":"..."}],
  "categories": {"image":{"fit":"...","try":"...","cost":"..."}, "video":{}, "data":{}, "writing":{}, "coding":{}, "longform":{}},
  "tryList": [{"name":"...", "cost":"...", "why":"..."}],
  "sourceNote": "一句话来源核验说明，不要贴完整 URL 清单"
}
```

字段里的值一律是普通文字，由 `weekly_card.py` 转义；不要自己往 JSON 里写 HTML 标签。`releasesStatus` 必须如实：有已核实发布用 `confirmed`，确认没有新发布用 `none`，无法核验用 `unverified`。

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
   “WorkBuddy 已上架/能用”只认官方页和用户界面；外部公告只能说已发布，不能当作 WorkBuddy 可用。传闻/即将发布不算。
3) 读 snapshot 的 addedOfficialModels / removedOfficialModels / modelListChanged / changelogRecent。
   没有新模型也要看这份现场快照，不能看旧 weekly-pack 的 changes:[] 就说“无新发布”。
   任一来源失败或 collectionStatus=partial → 按无法完整核验处理，不能写“无新发布”。
4) 把周更内容写成 <stateDir>/weekly-data-<date>.json（结构见 references/weekly-card-data.example.json，字段值全是普通文字）。
   然后运行 python3 scripts/weekly_card.py --data <stateDir>/weekly-data-<date>.json。
   然后读取脚本生成的 <stateDir>/weekly-cards/weekly-widget-<date>.json，把 title、widget_code、loading_messages 三个字段原样传给 show_widget（不要再改 HTML/CSS）。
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
