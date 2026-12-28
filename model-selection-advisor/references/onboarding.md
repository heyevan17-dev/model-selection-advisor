# 客户首次安装 / 自动周更配置引导（v0.21）

1. 安装 zip（或复制目录）到 WorkBuddy 技能目录：`~/.workbuddy-ai/skills/model-selection-advisor/`。
2. 新开对话说：“用 model-selection-advisor 帮我设每周自动周更。”
   Agent 会先确认：平台/套餐/常用场景（默认 WorkBuddy 国内版），以及想周几几点（默认周一 09:00 Asia/Shanghai）。
3. 创建 WorkBuddy 定时任务时，WorkBuddy 5.13.4 只提供「允许完全访问」（可读写本机文件、联网、运行命令）。
   用户必须自己勾选风险确认并点「允许完全访问」；**agent 不得代勾或绕开**。如果用户不接受，不要创建，给可粘贴 prompt 就行。
4. 让第一个周期立即做一次现场采集：任务会运行 `python3 scripts/weekly_collect.py --date <YYYY-MM-DD>`，
   官方 Model/Changelog/定价/积分页 → `~/.workbuddy-ai/model-selection-advisor-state/weekly-snapshots/<date>.json`；
   然后用搜索补上一周 `releaseCandidates`，把内容写成 `<stateDir>/weekly-data-<date>.json`。
5. 运行 `python3 scripts/weekly_card.py --data <stateDir>/weekly-data-<date>.json`。脚本用固定模板生成
   `weekly-cards/weekly-widget-<date>.json` 载荷；Agent 随后把它里面的 `title`/`widget_code`/`loading_messages` 原样交给 `show_widget`，在**当前对话里**渲染。**周更卡片样式由脚本决定，不由模型生成。**
6. 可验证：WorkBuddy 定时任务页能看到“每周一 09:00（或用户选的时间）下次执行”，
   状态目录出现 `weekly-snapshots/<date>.json`、`weekly-data-<date>.json`、`weekly-cards/weekly-widget-latest.json` 与 `last-seen.json`，并且**当前对话里**出现固定样式的可视卡片。
7. 没有 `show_widget`（或调用失败）时，Skill 只能告知无法在对话内渲染；不会改开浏览器或改用文字长报告。WorkBuddy 的对话内卡片必须由会话模型发起 `show_widget`，这是宿主限制。
8. 换电脑/重置工作区：状态目录是本机的；没有上一期快照就从官方 Model 页现场抓，不能编“0 条变化”。
