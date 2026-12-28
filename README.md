# 模型选型参谋 · WorkBuddy 模型选择 Skill

一个只给建议、不改设置的模型选型助手。当前主要为 **WorkBuddy 国内版** 设计：用户问“我该用哪个模型”时，用看得到的价格、能力和当前可见菜单给一个能直接执行的首选；用户不知道选什么时，会弹出可点选项而不是让人猜。

当前测试包版本：**v0.23（2026-12-28）**。

> **非官方测试版**：本项目不是腾讯、WorkBuddy、Anthropic、OpenAI、Moonshot、智谱或其他模型厂商的官方项目，也不代表其立场。模型名称/价格/测试/商标归各自权利人。资料截至 2026-12-25（随包说明），请以你的客户端为准。当前是测试包，不承诺生产可用或持续维护。

## 安装

1. 在本仓库页面点击 **Code → Download ZIP**（或 `git clone` 本仓库），解压。
2. 把仓库里的 `model-selection-advisor/` 文件夹放进 WorkBuddy 用户技能目录：
   - macOS/Linux: `~/.workbuddy-ai/skills/model-selection-advisor/`
   - Windows: 你的用户目录下 `.workbuddy-ai/skills/model-selection-advisor/`
3. 重开 WorkBuddy 或新开对话，对助手说：`请用 model-selection-advisor 技能回答：…`

## 首次使用 / 每周自动周更

说：`用 model-selection-advisor 帮我设每周自动周更`。

- 它会先确认时间（默认周一 09:00，Asia/Shanghai）与范围。
- **自动任务必须点名技能**：定时任务不会自动继承当前对话的技能上下文。创建或修改定时任务时，任务 prompt 的**第一句必须写**“请使用 model-selection-advisor 技能（Skill）完成本次「模型选型参谋」每周模型速览”，并让它先读 `references/scheduling.md`、`references/card-protocol.md`、`references/weekly-collection-protocol.md`。只写周更步骤不够；创建后要读回 prompt 核对技能名。
- **三张卡都用固定模板并显示在当前对话**：日常选型、同题对比、每周模型速览各有一份固定模板；模型只替换当轮事实，然后直接调用 `show_widget`，由 WorkBuddy 在对话里渲染。模型不重画版式。
- **推荐结果跨机器一致**：日常选型由 `scripts/rank_workbuddy.py` 按随包目录/周包计算；同一包版本、场景和档位，首选及两档顺序在所有机器相同，模型不得临场改排序。
- 在 WorkBuddy 5.13.4 创建定时任务时只提供 **允许完全访问**。需要你本人确认授权；不接受就不要开启，只复制提示词手动设置。
- 周更触发时会先运行 `scripts/weekly_collect.py` 现场抓 WorkBuddy 官方 Model 文档、Changelog、定价、Credits，再用搜索查上一周新发布，写入用户本机状态：
  `~/.workbuddy-ai/model-selection-advisor-state/weekly-snapshots/<日期>.json`
  与 `last-seen.json`。不依赖开发者每周手工更新周包。
- 周更由模型按固定模板填已核事实，不出分数、百分比或排名；不再自动打开浏览器，也不用文件卡或长报告替代。
- **宿主边界**：WorkBuddy 只有在会话模型调用 `show_widget` 时才会把卡片渲染进对话。如果模型不调用或当前宿主没有该工具，Skill 无法强制出卡，会明确说明无法渲染。

详细步骤见 [安装与测试说明](model-selection-advisor/README-TESTER.md) 与 `model-selection-advisor/references/onboarding.md`。

## 主要能力

- 全量 28 个候选（官方 19 + 其它已知 4 + Gemini 4 家族 5）；未知写 gap，不当淘汰。
- 「免费推荐榜」「会员推荐榜」两档；「不知道选哪个」用原生 `AskUserQuestion` 选项。
- 周更「每周模型速览」固定样式卡片：最近发布、六类用法（图片/视频/数据分析/写作/编程/长文）、本周可以试试。
- 同题对比：简版两列表，双方同项成绩才判胜。
- WorkBuddy 5.13.4 无直接生图入口；只能看参考图、写要求，不承诺平台内出图。

## 数据与限制

- 候选/价格里含 2026-12-25 一个开发者示例账号的菜单观察（`userMenuSeen`、部分 `0.00x`）。**这不是你的账户。**请以你自己的界面为准；0.00x 可能是限时活动。
- 缺 AA v5.1.1 同版分的模型、缺倍率的模型明确写“未核到”。不代表差。
- 周更现场采集依赖公开网站可访问；来源失败时应显示“本周无法核验”，不会假装没有新发布。
- 配色和像素级外观不要求在每台机器完全一致；要求一致的是内容事实、卡片结构和同一场景/档位的推荐顺序。另一台电脑曾出现只有文字没有卡片，已确认当时的自动任务 prompt 没有明确调用本技能。v0.23 起创建/修改自动任务时第一句必须点名 Skill 并读回核对；宿主是否调用 `show_widget` 仍由会话模型决定，不能承诺任何模型都绝对出卡。定时任务也可能排队延迟。

## 开发/检查

在仓库根目录执行：

```bash
python3 model-selection-advisor/scripts/verify_skill.py
python3 model-selection-advisor/scripts/weekly_collect.py --date 2026-12-28 --out /tmp/smoke.json
python3 model-selection-advisor/scripts/rank_workbuddy.py --scene general --tier current
```

`verify_skill.py` 通过后说明包结构与周包引用一致；`weekly_collect.py` 验证现场采集链路。

## 许可证

[MIT](LICENSE)。项目中提到的模型名称、测试数据与官方链接归各自权利人，仅作引用与说明。
