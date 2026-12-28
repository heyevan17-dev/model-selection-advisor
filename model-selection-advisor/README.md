# 模型选型参谋 · Skill v0.21

轻量、只读的模型选型建议。当前主线：**WorkBuddy 单平台**。只推荐，不改用户设置。

## 首次安装

先看 `references/onboarding.md`：安装 → 说“用 model-selection-advisor 帮我设每周自动周更” → 用户自己确认 WorkBuddy 权限 → 检查下次执行时间 + 本机状态目录 + 周更是否在当前对话里渲染固定样式卡片。

## 安装

- 源目录：`model-selection-advisor/`（本仓库）
- WorkBuddy 已安装路径：`~/.workbuddy-ai/skills/model-selection-advisor/`
- 首次安装：把本仓库的 `model-selection-advisor/` 文件夹复制到上面的技能目录。
- 后续升级：`rsync -a --delete model-selection-advisor/ ~/.workbuddy-ai/skills/model-selection-advisor/`
- 不需要重新“导入安装包”；下一次技能调用读取磁盘上的新文件。

## 现在会怎么回答（v0.21）

- 从 **28 个候选**出发：官方 19 全部 + 4 个其它已知 + Gemini 4 五款。
  数据现状：16 个有同版综合分（其中 12 个有倍率、可排序）、12 个缺同版分、22 个有倍率。缺数据不是差。
- 两张固定榜单：**免费推荐榜**（不升级 · 0积分优先）/ **会员推荐榜**（已有会员 / 愿意升级）。
- 排序用 `scripts/rank_workbuddy.py`；不盲信 0.00x；0.00x 可能限时。
- 用户说“不知道选哪个/没想好”：必须用 **AskUserQuestion** 弹可点选项（1题/轮、最多3轮；不在正文写 ABCD）。
- 周更：模型只写结构化内容 JSON，再运行 `scripts/weekly_card.py`；固定模板 `references/weekly-widget.template.html` 生成完整的 `show_widget` 载荷，模型原样转交，让卡片在当前 WorkBuddy 对话里渲染。**不出现任何分数/百分比/排名**。
  样式与 HTML 不由模型生成；但不自动开浏览器、不发文件卡、不退回长文。宿主没有 `show_widget` 或模型没有调用时，只能如实说明无法在对话内渲染。
- 同题对比：`comparison-card.widget.html` 的简版（综合条 + 两列事实表）；双方同项成绩才能判胜。
- **WorkBuddy 5.13.4 没有生图/生视频入口**（2026-12-25 用户实机确认）。效果图只能帮看参考图、写要求，不能承诺 WorkBuddy 内出图。

## 文件

- `SKILL.md` — 主入口（语气、规则、流程）
- `references/selection-card.widget.html` — 日常选型卡（固定配色，用户已认可）
- `references/comparison-card.widget.html` — 同题对比卡（轻量版）
- `references/weekly-widget.template.html` — 周更对话内原生卡的固定 HTML/CSS 片段模板（只由脚本填充）
- `references/weekly-card-data.example.json` — 周更内容 JSON 的字段示例
- `references/runtime-compatibility.md` — 宿主限制、为何改为脚本预生成载荷，以及验证方式
- `references/workbuddy-model-catalog-2026-12-25.json` — 全量候选与倍率/分数
- `references/weekly-pack.json` — 周包（不可手改语义）
- `references/rules.md` — 规则速查 v0.21
- `references/response-examples.md` — 回答样例
- `references/ask-user-question.md` — AskUserQuestion 用法
- `references/scheduling.md` — 周更自包含提示词
- `references/last-seen.json` — 上次已读周包版本
- `scripts/rank_workbuddy.py`、`scripts/weekly_card.py`、`scripts/verify_skill.py` — 排名 / 周更原生卡载荷构建 / 自检

## 自检

```bash
python3 model-selection-advisor/scripts/verify_skill.py
```
