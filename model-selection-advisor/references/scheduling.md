# 定时提醒 · 自包含提示词（v0.24）

## 用户看到的定时任务提示词（只复制这三句）

```text
请使用 model-selection-advisor 技能，给我做本周的「每周模型速览」。
范围：<平台 / 套餐 / 关注范围>。
请按技能里的周更流程执行，把结果直接显示在当前对话里。
```

这就是放进 WorkBuddy 定时任务的全部内容。只按用户情况改第 2 行，不要把 `references/`、脚本名、模板名、`show_widget`、命令、文件路径、状态目录、时区算法或内部步骤补进 prompt；Skill 被调用后会自己读取内部文件。

- 第一句必须出现 `model-selection-advisor 技能`。只写“每周出速览”“运行 weekly_collect.py”或“按模板出周更”不够。
- 不要写“官方模型目录、更新日志、Changelog、定价、积分、v3/config、snapshot、releaseCandidates”等技术词；这些由 Skill 内部处理，用户只需要知道这是每周模型速览。
- 创建/修改后在 WorkBuddy 定时任务界面读回：用户可见 prompt 要短、首句点名 Skill、没有技术路径；同时核对重复时间、模型和权限符合用户选择。不能声称已改而实际没改。
- 默认建议周一 09:00（Asia/Shanghai），按用户选择填 WorkBuddy 的重复时间；不要把时间/时区写进上面三句。

## 技能内部执行细则（用户不需要看到或编辑）

下面内容由 Skill 自动读取并执行，**不复制进用户可见的定时任务 prompt**。

1. 先按 `references/weekly-collection-protocol.md` 现场采集并核对事实：运行 `python3 scripts/weekly_collect.py --date <YYYY-MM-DD>`，落 `<stateDir>/weekly-snapshots/<date>.json`；官方 Model/Changelog/定价/Credits 与可用的 v3/config 都记录 fetchedAt、URL、sha256、lastUpdated。
2. 用搜索查上一周（周一 00:00 到周日 23:59，Asia/Shanghai）的新发布；只有官方原文 URL+日期才写进 snapshot 的 `releaseCandidates`。传闻/即将发布不算。WorkBuddy 是否上架只认官方页和用户界面。
3. 读 snapshot 的 `addedOfficialModels` / `removedOfficialModels` / `modelListChanged` / `changelogRecent`；和上次成功快照对比。**旧 weekly-pack 的 `changes:[]` 不能当“没有新发布”的证据**。任一来源失败或 `collectionStatus=partial` → 写“本周无法完整核验”，不能写“本周没有新发布”。
4. 按 `references/card-protocol.md`，复制 `references/weekly-update.widget.html` 固定模板，只用 snapshot 的已核事实替换占位符；保留 class、结构、栏目和字段顺序（配色/字体可按宿主主题适配）。然后直接调用 `show_widget`：标题 `每周模型速览_<YYYY-MM-DD>`、`widget_code=<填好的完整模板>`、`loading_messages="正在整理本周模型速览…"`（一个字符串，不是数组）。让卡片直接显示在当前对话里。
5. 没有 `show_widget`、调用失败或模板无法填完整：明确告诉用户“当前会话无法渲染原生卡片”并停止；不用浏览器、文字清单、Markdown 伪卡片或 HTML 代码块替代。
6. 成功后只更新 `<stateDir>/last-seen.json` 的 `lastSeenAt`、`lastSnapshotDate`、`lastSnapshotFile`；不改 `weekly-pack.json`，不改任何设置。卡片外最多 2 句，不重抄卡片全文、不贴 19 款全名单或采集日志。

**展示结构固定**：顶端给出覆盖周期、日期、一句本周最值得知道的事和两三句说明；「最近发布」每条写模型名、日期、能做什么、在哪能用、能不能试，最多 8 条；「按类别看」六类（图片、视频、数据分析、写作·资料、编程、长文），没有数据写“未核到”；「本周可以试试」最多 3 条，带花费，没有就写“本周先不用折腾”。没有新发布写“本周暂无已核实的新发布”，来源失败写“本周无法完整核验”。**不要评分/分数/百分比/排名**；价格用“不扣积分 / 0.xx 倍 / 未核到”说。

**一致性边界**：三张卡共用结构固定、来源固定的模板。日常推荐由 `rank_workbuddy.py` 的确定性排序保证同包版本/同场景/同档位一致。宿主只在会话模型调用 `show_widget` 时渲染原生卡片；Skill 无法强制模型发起调用，但同一入口提示词会先明确点名本技能。

## 定时能力与状态

有宿主定时任务工具且用户已确认时，可以按上面的三句短 prompt 创建/修改。没有工具或用户没确认时，给用户这三句让用户自己设置，不能假称已创建或已修改。改时间、关注项、暂停或停止，让用户在 WorkBuddy 定时任务列表里编辑；不能谎称已改。

没有定时能力的宿主：每次会话开始时看 `<stateDir>/last-seen.json` 的 `lastSnapshotDate` 与最新 snapshot；有更新就把变化放最前。`lastSnapshotDate` + `lastSnapshotFile` 是 v0.18 起的新鲜度依据；旧 `lastSeenPackVersion` 只作遗留字段。没有上次快照就说明无上次版本，不得编造变化。
