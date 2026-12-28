# 客户首次安装 / 自动周更配置引导（v0.19）

1. 安装 zip（或复制目录）到 WorkBuddy 技能目录：`~/.workbuddy-ai/skills/model-selection-advisor/`。
2. 在 WorkBuddy 输入栏把模型切到 **DeepSeek-V4.1-Flash**（2026-12-28 已实测能调用 `show_widget` 并显示周更卡片；另一台电脑的 **Hy4.1 flash** 截图只输出了长文字、没有卡片）。
3. 新开对话说：“用 model-selection-advisor 帮我设每周自动周更。”
   Agent 会先确认：平台/套餐/常用场景（默认 WorkBuddy 国内版），以及想周几几点（默认周一 09:00 Asia/Shanghai）。
4. 创建 WorkBuddy 定时任务时，WorkBuddy 5.13.4 只提供「允许完全访问」（可读写本机文件、联网、运行命令）。
   用户必须自己勾选风险确认并点「允许完全访问」；**agent 不得代勾或绕开**。如果用户不接受，不要创建，给可粘贴 prompt 就行。
5. 让第一个周期立即做一次现场采集：任务会运行 `python3 scripts/weekly_collect.py --date <YYYY-MM-DD>`，
   官方 Model/Changelog/定价/积分页 → `~/.workbuddy-ai/model-selection-advisor-state/weekly-snapshots/<date>.json`；
   然后用搜索补上一周 `releaseCandidates`，最后用 `show_widget` 渲染 `weekly-update.widget.html` 的原生可视卡片。卡片外最多 2–3 句结论，出现长报告时视为失败。
6. 可验证：WorkBuddy 定时任务页能看到“每周一 09:00（或用户选的时间）下次执行”，
   状态目录出现 `weekly-snapshots/<date>.json` 与 `last-seen.json`，并且对话里确实出现可视化周更卡片。
7. 如果页面上只有长文字、没有卡片：先切到 **DeepSeek-V4.1-Flash** 重试；仍没有就检查当前 WorkBuddy 是否提供 `show_widget`。不要用长文报告当作成功。
8. 换电脑/重置工作区：状态目录是本机的；没有上一期快照就从官方 Model 页现场抓，不能编“0 条变化”。
