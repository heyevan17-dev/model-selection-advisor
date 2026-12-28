# 周更采集协议 v1（2026-12-28）— 先到固定来源采集，再总结

**根因**：此前周更只读 `weekly-pack.json` 的 `changes=[]`。该文件是 12-24 的开发者手工周包；
周更触发时既不会抓网页，也被 "禁止网页搜索" 拦住。所以「没有新发布」只是“没人改周包”，不是事实。
**原则**：事实从**每次现场检索/抓取的来源快照**来，不能靠开发者每周手改。周包可以继续用，但不再是周更事实源。

## 每次周更的固定步骤

1. **确认窗口**：以 Asia/Shanghai 的今天为 runDate；核对“上次成功采集日期 → 今天”之间。
   上一周按自然周：上上周一 00:00 至上周日 23:59（用户说“上周发布的”就用这个窗口）。
2. **固定来源，先抓再看**。执行：
   ```bash
   python3 scripts/weekly_collect.py --date <YYYY-MM-DD>
   ```
   它现场抓取并落盘 用户本机状态目录 `~/.workbuddy-ai/model-selection-advisor-state/weekly-snapshots/<date>.json`：
   - WorkBuddy 官方 Model 页：模型表格（模型名+简介）、页面 `lastUpdated`、sha256；
   - WorkBuddy 官方更新日志：最近版本/日期、是否有模型相关条目；
   - WorkBuddy 定价、Credits；
   - WorkBuddy 官方 `/v3/config`：只有已登录宿主可用；`models=null` 标 `auth_required`，不能当已核。
   若某来源失败：snapshot 中 `errors` 记录下来，最终对应项写“未核到/本周无法核验”。
3. **找“上周发布”的外部新闻（搜索只做线索，不当证据）**：
   用宿主可用的搜索/网页工具，搜索上一周：
   - `WorkBuddy 新模型 上线 {上周日期范围}`
   - `AI 大模型 发布 {上周日期范围}`
   - `site:artificialanalysis.ai/articles {月份 年份}`
   - 厂商官方公告 / 官方博客 / 发布说明（OpenAI、Anthropic、Kimi、Qwen、GLM 等）。
   只有能给出**官方原文 URL + 发布日期**的才写进 snapshot 的 `releaseCandidates`；
   传闻/远景/“即将发布”不算。
4. **整理沉淀**：在 snapshot 的 `releaseCandidates` 写（未确认的不要写）：
   ```json
   {"name":"...", "date":"2026-12-22", "maker":"...", "sourceUrl":"...", "sourceType":"official|independent",
    "whatItDoes":"一句人话", "availability":"WorkBuddy 已上架/外部已发布/未核", "canTry":"能试吗，花多少积分",
    "status":"confirmed|unconfirmed"}
   ```
   同时看 snapshot 的 `addedOfficialModels` / `removedOfficialModels`（19 官方名单 diff）。
5. **对比上次**：本机状态目录 `<stateDir>/last-seen.json` 的 `lastSnapshotDate` 到最后成功快照；上次失败的窗口一起查。
   找不到上次快照就注明“无上次记录”，不能编“0 条变化”。
6. **最后必须用固定脚本生成、再调用 `show_widget` 渲染**：把内容写成 `<stateDir>/weekly-data-<date>.json`（字段见 `weekly-card-data.example.json`），运行 `python3 scripts/weekly_card.py --data <stateDir>/weekly-data-<date>.json`。脚本用固定模板 `weekly-widget.template.html` 生成 `weekly-cards/weekly-widget-<date>.json`（含 `title`/`widget_code`/`loading_messages`）。**在同一轮把这三个字段原样传给 `show_widget`，让卡片像普通 WorkBuddy 卡片一样渲染在对话里。** 不写 HTML/CSS，不自动开浏览器，也不把周更写成文字报告。
   最近发布来自 snapshot 的 `releaseCandidates` 和 model list diff，**不从旧 weekly-pack 的 changes 读**。
   - primary sources 失败 / 没搜到：写“本周未核到（缺来源）”，不能写“本周没有新发布”；
   - 只有所有固定来源都 200 + 搜索完成且没找到，才可写“本周暂无已核实的新发布”；
   - 不说分数/百分比/排名（周更的既有要求）。
   - JSON 校验失败 / 脚本报错：根据报错修 JSON 后重跑；不要改由模型手写 HTML、长报告或 Markdown 伪卡片。若宿主没有 `show_widget` 或调用失败，就如实说本次无法在对话内渲染卡片并给出错误，不要换成浏览器或长文。
7. **写回 last-seen**：成功采集/总结后更新
   `lastSeenAt=<date>`, `lastSnapshotDate=<date>`, `lastSnapshotFile=weekly-snapshots/<date>.json`；
   保留原 `lastSeenPackVersion` 只作旧字段，不再拿它判新鲜。
   没有写权限就明确告知，不能假装已写。
8. 用户可读的小结以对话内 `show_widget` 渲染的卡片为准；卡片外只留最多 2 句，不要贴日志/术语。

## 来源登记（固定清单）

见 `weekly-source-registry.json`。注意：
- **能否用/在哪上架** 以 WorkBuddy 官方 Model 页 + 更新日志 + 用户界面为准；
- 外部新闻只说明“厂家发布了什么”，不代表 WorkBuddy 已上架；
- `weekly-pack.json` 是 12-24 的旧材料源，**不能当 fresh 源**；
- `workbuddy-model-catalog-2026-12-25.json` 的 asOf=12-25，可做候选/价格底账，但 release date 缺失；
- 所有抓取的结果必须有 fetchedAt、URL、sha256 / 原文日期。
