# 客户首次安装 / 自动周更配置引导（v0.24）

1. 安装 zip（或复制目录）到 WorkBuddy 技能目录：`~/.workbuddy-ai/skills/model-selection-advisor/`。
2. 新开对话说：“用 model-selection-advisor 帮我设每周自动周更。”
   Agent 会先确认：平台/套餐/常用场景（默认 WorkBuddy 国内版），以及想周几几点（默认周一 09:00 Asia/Shanghai）。
3. **自动任务的提示词只写三句自然语言（v0.24 硬要求）**。第一句必须点名 `model-selection-advisor 技能`，后面只写适用范围和“按技能里的周更流程执行”。完整模板在 `references/scheduling.md` 顶部；不要把 `references/`、脚本名、模板名、`show_widget`、命令、技能目录或状态目录写进用户可见的定时任务提示词。

   可复制给用户的示例（按用户情况改第二行）：

   > 请使用 model-selection-advisor 技能，给我做本周的「每周模型速览」。
   > 范围：WorkBuddy 国内版，不限套餐和场景。
   > 请按技能里的周更流程执行，把结果直接显示在当前对话里。

   定时任务不会自动继承当前对话的技能上下文，所以第一句必须点名 Skill；但文件路径、脚本、模板、命令和内部步骤都留在 Skill 的后台文件里，由技能加载后自己读取。创建/修改后读回任务 prompt：必须短、首句含 `model-selection-advisor 技能`、没有技术路径。
4. 创建 WorkBuddy 定时任务时，WorkBuddy 5.13.4 只提供「允许完全访问」（可读写本机文件、联网、运行命令）。
   用户必须自己勾选风险确认并点「允许完全访问」；**agent 不得代勾或绕开**。如果用户不接受，不要创建，给可粘贴的短 prompt 就行。
5. 让第一个周期立即做一次现场采集：任务运行 `python3 scripts/weekly_collect.py --date <YYYY-MM-DD>`，
   官方 Model/Changelog/定价/积分页 → `~/.workbuddy-ai/model-selection-advisor-state/weekly-snapshots/<date>.json`；
   然后用搜索补上一周 `releaseCandidates`。这些都在 Skill 内部执行，不写进用户可见提示词。
6. 按 `references/card-protocol.md` 复制 `references/weekly-update.widget.html`，只用 snapshot 里已核实的发布与可用性替换占位符，再直接调用 `show_widget` 在**当前对话里**渲染。不要把卡片交给浏览器或文件卡。
7. 可验证：WorkBuddy 定时任务页能看到“每周一 09:00（或用户选的时间）下次执行”，任务 prompt 简短且第一句点名了 `model-selection-advisor 技能`，状态目录出现 `weekly-snapshots/<date>.json` 与 `last-seen.json`，并且**当前对话里**出现固定结构的可视卡片。
8. 没有 `show_widget`、调用失败或模板无法填完整时，Skill 明确告知无法在对话内渲染；不会改开浏览器或改用文字长报告。WorkBuddy 的对话内卡片必须由会话模型发起 `show_widget`，这是宿主限制。
9. 换电脑/重置工作区：状态目录是本机的；没有上一期快照就从官方 Model 页现场抓，不能编“0 条变化”。同一包版本、同一场景和档位的日常推荐由同一排序脚本决定，不因机器或模型改变。
