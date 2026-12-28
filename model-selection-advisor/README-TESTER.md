# 模型选型参谋 v0.19 · 同事测试包（2026-12-28）

这是一个**干净包**：不含开发机器的 `weekly-snapshots`、`last-seen`，第一次运行自己采集；也不含聊天记录。

## 安装

1. 解压本包，把 `model-selection-advisor/` 文件夹放进 WorkBuddy 的用户技能目录：
   - macOS: `~/.workbuddy-ai/skills/model-selection-advisor/`
   - 如有「技能→导入」入口，也可以导入 zip。
2. 重开 WorkBuddy（或新开对话），使用 `model-selection-advisor` 技能。
3. 周更或验收卡片前，在输入栏把模型切到 **DeepSeek-V4.1-Flash**（已实测能调用 `show_widget` 出卡片）。不要用 Hy4.1 flash 做周更：2026-12-28 的截图里它只输出长文字、没有卡片。

## 测什么

A. 日常提问：`请用 model-selection-advisor 技能回答：我在 WorkBuddy 平时写方案、查资料，先选哪个模型？`
B. 自动周更：`用 model-selection-advisor 帮我设每周自动周更`
   - 先告诉你想周几几点（默认周一 09:00，Asia/Shanghai）。
   - WorkBuddy 5.13.4 创建定时任务时只提供「允许完全访问」。需要**你自己勾选**“我已了解风险”并确认；不同意就不创建，改为复制 prompt 自行设置。
   - 它会跑一次现场采集：官方 Model 文档、Changelog、定价、Credits → 本机状态目录，再用 `show_widget` 渲染「每周模型速览」原生可视卡片。卡片外只应有 2–3 句摘要，不应出现长篇“来源核验 / 19 款官方名单”。
C. 看本地是否写入（不是云端）：
   `~/.workbuddy-ai/model-selection-advisor-state/weekly-snapshots/<日期>.json`
   `~/.workbuddy-ai/model-selection-advisor-state/last-seen.json`
D. 周更时间点确认 WorkBuddy「定时任务」页的「下次执行」，并看自动结果是否会引用上一条周的发布。

## 必须知道

- 这个测试包的候选表/价格里有 2026-12-25 开发者账号的示例菜单（`userMenuSeen`、某些 `0.00x`）。**不代表你的账户**；最终以你界面菜单为准。若你的菜单不同，请把截图/差异发给开发者。
- 这个包未包含开发者的每周状态快照；初跑会从官方模型页现抓，不会继承开发者的 last-seen。若出现“无上次快照”，是正常的。
- 定时任务需要允许完全访问；拒绝权限则无法自动周更。
- 周更卡依赖 WorkBuddy 自带的 `show_widget`，已验证宿主为 **WorkBuddy 5.13.4（macOS）**、模型为 **DeepSeek-V4.1-Flash**。如果你的客户端/模型没有成功出卡，先切到 DeepSeek-V4.1-Flash 重试；不要用文字长报告当作替代。
- 每周触发可能排队，WorkBuddy 可能延迟出结果。
- 第二台电脑已复现过“Hy4.1 flash 只出长文字、无卡片”；v0.19 已加模型提示、出卡前置和失败处理，仍需在你的电脑按上面的模型设置复验。请记录：安装是否成功、是否弹出引导、权限提示、任务是否创建、首跑是否出现卡片、快照路径是否存在、下一次执行显示。
