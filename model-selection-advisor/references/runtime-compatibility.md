# 周更卡片：为什么改由脚本渲染（v0.20，2026-12-28）

## 根因

v0.18/v0.19 把周更卡片交给会话模型调用 WorkBuddy 的 `show_widget`：

- 本机 DeepSeek-V4.1-Flash 的手动周更调用了 `show_widget`，日志 `success:true`，卡片正常；
- 另一台电脑的截图里，模型选择器是 Hy4.1 flash，结果是长篇文字，没有卡片；
- v0.19 试图用“必须用 DeepSeek-V4.1-Flash / 先出卡 / 禁止长文”等提示词修正，但 `show_widget` 是否被调用仍由会话模型决定。**因此只要渲染依赖模型，就不能保证换模型后呈现一致。**

这是平台机制层面的限制：Skill 是指令，不是前端渲染器。靠加严提示词不能解决模型不调用工具的问题。

## v0.20 方案：模型给数据，脚本出样式

```
weekly_collect.py  →  weekly-snapshots/<date>.json
搜索/整理           →  weekly-data-<date>.json（模型只写内容）
weekly_card.py     →  weekly-cards/weekly-card-<date>.html + weekly-card-latest.html
                    →  默认浏览器自动打开（本地文件，不联网）
```

- 固定模板：`references/weekly-card.template.html`（HTML/CSS 全部内置）。
- 固定渲染器：`scripts/weekly_card.py`（字段校验、HTML 转义、固定字段顺序、自动打开）。
- 固定内容契约：`references/weekly-card-data.example.json`。
- 周更不再调用 `show_widget`；输入字段一律作为纯文本转义，模型没有机会改 CSS/结构。
- 旧的 `weekly-update.widget.html` 已移除；旧定时提示词中的 `show_widget`/`read_me`/widget 引用全部作废。
- 模型只负责内容（检索与措辞）。换模型可能影响内容质量，但不会改变卡片外观与排版算法。

## 验证方式

1. 用合法 JSON 运行 `weekly_card.py --no-open`，检查生成文件的字段、样式来源和 HTML 转义。
2. 用 `--out-dir /tmp/...` 跑合成样例，不应碰用户真实状态目录。
3. 检查 `weekly_card.py` 的模板没有外部依赖，且 `weekly-card-data.example.json` 不包含真实数据。
4. 实际浏览器自动打开由 `webbrowser.open` 完成；在无图形/无默认浏览器环境下会返回 `opened:false`，但 HTML 文件仍会写入。
5. 2026-12-28 已用合成的 2026-12-28 数据生成并渲染预览卡片（7 条发布、六类用途、3 条可以试试），HTML/CSS 由固定模板产出。

## 备注

- 本版本保证的是**样式与渲染不依赖模型**；WorkBuddy 仍负责触发任务和生成内容 JSON。如果连触发也不希望经过模型，可另由操作系统定时器直接运行 `weekly_card.py`；这不影响当前固定样式的交付方式。
