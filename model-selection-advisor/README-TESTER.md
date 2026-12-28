# 模型选型参谋 v0.24 · 同事测试包（2026-12-28）

这是一个**干净包**：不含开发机器的 `weekly-snapshots`、`last-seen`，第一次运行自己采集；也不含聊天记录。

## 安装

1. 解压本包，把 `model-selection-advisor/` 文件夹放进 WorkBuddy 的用户技能目录：
   - macOS: `~/.workbuddy-ai/skills/model-selection-advisor/`
   - 如有「技能→导入」入口，也可以导入 zip。
2. 重开 WorkBuddy（或新开对话），使用 `model-selection-advisor` 技能。

## 测什么

A. 日常提问：`请用 model-selection-advisor 技能回答：我在 WorkBuddy 平时写方案、查资料，先选哪个模型？`
B. 自动周更：`用 model-selection-advisor 帮我设每周自动周更`
   - 先告诉你想周几几点（默认周一 09:00，Asia/Shanghai）。
   - WorkBuddy 5.13.4 创建定时任务时只提供「允许完全访问」。需要**你自己勾选**“我已了解风险”并确认；不同意就不创建，改为复制 prompt 自行设置。
   - **自动任务的可见提示词只写三句**：第一句点名 `model-selection-advisor 技能`，第二句只写范围，第三句让技能按周更流程执行并把结果显示在对话里。示例（按自己情况改第二行）：“请使用 model-selection-advisor 技能，给我做本周的「每周模型速览」。范围：WorkBuddy 国内版，不限套餐和场景。请按技能里的周更流程执行，把结果直接显示在当前对话里。”不要写文件路径、脚本、模板、`show_widget` 或命令；这些由 Skill 内部处理。创建后读回 prompt 核对。
   - 它会跑一次现场采集：官方 Model 文档、Changelog、定价、Credits → 本机状态目录；再按固定模板把已核事实直接调用 `show_widget` 渲染进**当前对话**。模型不重画版式。
C. 看本地是否写入（不是云端）：
   `~/.workbuddy-ai/model-selection-advisor-state/weekly-snapshots/<日期>.json`
   `~/.workbuddy-ai/model-selection-advisor-state/last-seen.json`
D. 周更时间点确认 WorkBuddy「定时任务」页的「下次执行」，并看自动结果是否会引用上一条周的发布。

## 必须知道

- 这个测试包的候选表/价格里有 2026-12-25 开发者账号的示例菜单（`userMenuSeen`、某些 `0.00x`）。**不代表你的账户**；最终以你界面菜单为准。若你的菜单不同，请把截图/差异发给开发者。
- 这个包未包含开发者的每周状态快照；初跑会从官方模型页现抓，不会继承开发者的 last-seen。若出现“无上次快照”，是正常的。
- 定时任务需要允许完全访问；拒绝权限则无法自动周更。
- 三张卡（日常选型、同题对比、周更）统一按 `references/card-protocol.md`：复制固定模板、只替换当轮事实，再直接调用 `show_widget`。不自动打开浏览器，不发文件卡，不退回长文。
- 日常推荐使用 `rank_workbuddy.py` 的确定性排序：同包版本、同场景/档位的首选与两档顺序在不同机器上应一致；模型只填模板，不重排。
- 宿主限制：配色/像素外观可有差异，但事实、结构和推荐顺序应一致；WorkBuddy 只有在会话模型调用 `show_widget` 时才渲染卡片。模型不调用或工具不可用时只能说明无法渲染，不能声称任何模型都绝对出卡。
- 每周触发可能排队，WorkBuddy 可能延迟出结果。
- 第二台电脑曾出现“Hy4.1 flash 只出长文字、无卡片”。已确认原因是当时的自动任务 prompt 没有明确调用本技能，未来运行没有加载 Skill 指令。v0.24 起用户可见 prompt 只保留三句自然语言（首句点名技能、只写范围、结果位置），文件路径/脚本/模板/命令都放在 Skill 内部。请重点复验：安装是否成功、是否弹出引导、权限提示、任务是否创建、**任务 prompt 是否是简短三句且第一句含 `model-selection-advisor 技能`**、首跑是否在**当前对话**出现固定结构卡片（不应弹浏览器）、快照和 last-seen 是否存在、下一次执行显示。若未出卡，请记录会话模型、是否调用了 `show_widget`、工具报错或日志。
