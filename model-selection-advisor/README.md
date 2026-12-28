# 模型选型参谋 · Skill v0.23

轻量、只读的模型选型建议。当前主线：**WorkBuddy 单平台**。只推荐，不改用户设置。

## 首次安装

先看 `references/onboarding.md`：安装 → 说“用 model-selection-advisor 帮我设每周自动周更” → 用户自己确认 WorkBuddy 权限 → 检查下次执行时间 + 本机状态目录 + 周更是否在当前对话里渲染固定样式卡片。

## 安装

- 源目录：`model-selection-advisor/`（本仓库）
- WorkBuddy 已安装路径：`~/.workbuddy-ai/skills/model-selection-advisor/`
- 首次安装：把本仓库的 `model-selection-advisor/` 文件夹复制到上面的技能目录。
- 后续升级：`rsync -a --delete model-selection-advisor/ ~/.workbuddy-ai/skills/model-selection-advisor/`
- 不需要重新“导入安装包”；下一次技能调用读取磁盘上的新文件。

## 现在会怎么回答（v0.23）

- 从 **28 个候选**出发：官方 19 全部 + 4 个其它已知 + Gemini 4 五款。
  数据现状：16 个有同版综合分（其中 12 个有倍率、可排序）、12 个缺同版分、22 个有倍率。缺数据不是差。
- 两张固定榜单：**免费推荐榜**（不升级 · 0积分优先）/ **会员推荐榜**（已有会员 / 愿意升级）。
- 同场景、同档位、同包版本，日常首选和两档顺序由 `scripts/rank_workbuddy.py` 计算，所有机器一致；模型不临场重排。
- 排序用 `scripts/rank_workbuddy.py`；不盲信 0.00x；0.00x 可能限时。
- 用户说“不知道选哪个/没想好”：必须用 **AskUserQuestion** 弹可点选项（1题/轮、最多3轮；不在正文写 ABCD）。
- 三张卡统一：日常、对比、周更都按 `references/card-protocol.md`，复制固定模板、替换当轮事实，然后直接调用 `show_widget`；不预生成 HTML 载荷、不自动开浏览器、不发文件卡、不退回长文。
- **自动任务必须点名 Skill（v0.23）**：定时任务不会继承当前对话的技能上下文。创建/修改任务时，prompt 第一句必须写“请使用 model-selection-advisor 技能（Skill）完成本次「模型选型参谋」每周模型速览”，并让它先读 `references/scheduling.md`、`references/card-protocol.md` 和 `references/weekly-collection-protocol.md`；创建后读回 prompt 核对。
- 周更：按现场采集的已核事实填 `references/weekly-update.widget.html`，**不出现任何分数/百分比/排名**。宿主没有 `show_widget` 或调用失败时，只能如实说明无法在对话内渲染。
- 同题对比：`comparison-card.widget.html` 的简版（综合条 + 两列事实表）；双方同项成绩才能判胜。
- **WorkBuddy 5.13.4 没有生图/生视频入口**（2026-12-25 用户实机确认）。效果图只能帮看参考图、写要求，不能承诺 WorkBuddy 内出图。

## 文件

- `SKILL.md` — 主入口（语气、规则、流程）
- `references/selection-card.widget.html` — 日常选型卡（固定配色，用户已认可）
- `references/comparison-card.widget.html` — 同题对比卡（轻量版）
- `references/weekly-update.widget.html` — 每周模型速览固定模板
- `references/card-protocol.md` — 三张卡统一的填模板、`show_widget` 调用与失败处理
- `references/workbuddy-model-catalog-2026-12-25.json` — 全量候选与倍率/分数
- `references/weekly-pack.json` — 周包（不可手改语义）
- `references/rules.md` — 规则速查 v0.23
- `references/response-examples.md` — 回答样例
- `references/ask-user-question.md` — AskUserQuestion 用法
- `references/scheduling.md` — 周更自包含提示词
- `references/last-seen.json` — 上次已读周包版本
- `scripts/rank_workbuddy.py`、`scripts/weekly_collect.py`、`scripts/verify_skill.py` — 排名 / 周更现场采集 / 自检

## 自检

```bash
python3 model-selection-advisor/scripts/verify_skill.py
```
