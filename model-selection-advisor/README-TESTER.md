# 模型选型参谋 v0.20 · 同事测试包（2026-12-28）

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
   - 它会跑一次现场采集：官方 Model 文档、Changelog、定价、Credits → 本机状态目录；再运行 `weekly_card.py`，用固定模板生成并自动打开「每周模型速览」HTML 可视卡片。**周更样式不依赖会话模型。**
C. 看本地是否写入（不是云端）：
   `~/.workbuddy-ai/model-selection-advisor-state/weekly-snapshots/<日期>.json`
   `~/.workbuddy-ai/model-selection-advisor-state/weekly-data-<日期>.json`
   `~/.workbuddy-ai/model-selection-advisor-state/weekly-cards/weekly-card-latest.html`
   `~/.workbuddy-ai/model-selection-advisor-state/last-seen.json`
D. 周更时间点确认 WorkBuddy「定时任务」页的「下次执行」，并看自动结果是否会引用上一条周的发布。

## 必须知道

- 这个测试包的候选表/价格里有 2026-12-25 开发者账号的示例菜单（`userMenuSeen`、某些 `0.00x`）。**不代表你的账户**；最终以你界面菜单为准。若你的菜单不同，请把截图/差异发给开发者。
- 这个包未包含开发者的每周状态快照；初跑会从官方模型页现抓，不会继承开发者的 last-seen。若出现“无上次快照”，是正常的。
- 定时任务需要允许完全访问；拒绝权限则无法自动周更。
- 周更卡由 `weekly_card.py` + 固定 HTML 模板在本机生成，并尝试打开默认浏览器；不依赖 `show_widget`，也不依赖用哪个会话模型。若只看到文字，请检查是否成功运行脚本、是否在 `weekly-cards/` 下生成 HTML 文件。
- 每周触发可能排队，WorkBuddy 可能延迟出结果。
- 第二台电脑已复现过“Hy4.1 flash 只出长文字、无卡片”；v0.20 已移除周更对模型和 `show_widget` 的依赖，改用脚本固定渲染。请重点复验：不管当前模型是什么，周更是否生成/打开同一张 HTML 卡。请记录：安装是否成功、是否弹出引导、权限提示、任务是否创建、首跑是否出现固定卡片（及浏览器是否弹出）、快照/内容 JSON/卡片路径是否存在、下一次执行显示。
