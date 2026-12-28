# 周更卡片：脚本预生成载荷，WorkBuddy 对话内渲染（v0.21，2026-12-28）

## 根因

WorkBuddy 的 `show_widget` 是宿主暴露给会话模型的工具。只有会话模型发起这次工具调用，宿主才会把返回结果渲染成对话里的原生卡片。Skill 只是说明文字，**没有能力绕过模型调用直接向对话注入一条卡片消息**。

- v0.18/v0.19 让模型自己填/画周更 HTML，再用 `show_widget` 展示。本机 DeepSeek-V4.1-Flash 曾调用成功；另一台电脑用 Hy4.1 flash 时只得到长文字、没有卡片。
- v0.19 用“必须用 DeepSeek / 先出卡 / 禁止长文”加强提示词，仍未改变“是否出卡由模型是否调用工具决定”这一结构。
- v0.20 改成脚本生成完整本地 HTML、自动打开浏览器。样式和渲染脱离了模型，但呈现位置在浏览器，不是用户要的 WorkBuddy 对话内，因此被否决。

## v0.21 方案：固定样式前置，模型只转交

```
weekly_collect.py  →  weekly-snapshots/<date>.json
搜索/整理           →  weekly-data-<date>.json（模型只写普通文字内容）
weekly_card.py     →  weekly-cards/weekly-widget-<date>.json
                       {title, loading_messages, widget_code}
模型原样调用         →  show_widget(title, widget_code, loading_messages)
WorkBuddy 宿主      →  在当前对话里渲染原生卡片
```

- 固定模板：`references/weekly-widget.template.html`。它是 `show_widget` 可接收的 HTML/CSS 片段，不含 `<html>`、`<head>`、`<body>`、`<!DOCTYPE>`，无脚本、无外链、无硬编码颜色。
- 固定构建器：`scripts/weekly_card.py`。它负责校验内容 JSON、HTML 转义、固定字段顺序、生成完整 `widget_code`，并写出可直接传给 `show_widget` 的三个字段。
- 固定内容契约：`references/weekly-card-data.example.json`。
- 模型不写或改 HTML/CSS，不决定配色、布局和排版；它只写文字内容，运行脚本，再把脚本生成的载荷原样转交给 `show_widget`。
- 旧的 `weekly-update.widget.html` 和 v0.20 的 `weekly-card.template.html` 都已移除。周更不再打开浏览器，不改用 `present_files` 文件卡或长报告。

这尽量把**样式与渲染内容**从模型手里拿走：换模型时，只要它转交同一份载荷，卡片外观就相同。它无法消除宿主层面的工具调用条件——`show_widget` 必须由会话模型发起。

## 验证方式

1. 运行 `python3 scripts/weekly_card.py --data <weekly-data.json> --out-dir /tmp/...`，确认只写出 `weekly-card-<date>.html` 片段、`weekly-widget-<date>.json`、`weekly-widget-latest.json`、`latest.json`；不启动浏览器，不依赖 `--no-open`。
2. 检查 `weekly-widget-<date>.json`：`title`、`loading_messages` 都是字符串，`widget_code` 是裸 HTML 片段；三个字段可直接作为 `show_widget` 的参数。
3. 检查模板没有文档外壳、脚本、外链、固定定位和硬编码颜色，使用 WorkBuddy 宿主主题变量。
4. 用同一份内容 JSON 连续构建两次：`widgetCodeSha256` 与 `weekly-widget-latest.json` 一致；评分/排名/百分比会被拒绝，HTML 注入会被转义。
5. 宿主要素：`show_widget` 在 WorkBuddy 5.13.4 中可用，调用格式为 `title`、`widget_code`、`loading_messages`。本机此前已有成功渲染记录；若当前模型不发起调用，或宿主不提供该工具，Skill 本身无法强制出卡。

## 必须保留的边界

- **样式来源不依赖模型，但卡片的显示仍依赖会话模型调用 `show_widget`。** 如果模型完全不调用、工具不可用或调用失败，Skill 只能如实说明无法在对话内渲染。
- 不会回退为：自动打开浏览器、`present_files` 文件卡、Markdown 伪卡片、HTML 代码块或长篇文字报告。
- 内容检索质量、是否按指令运行脚本和是否转交工具，仍属于模型执行任务的一部分；宿主何时触发周更任务也仍由 WorkBuddy 决定。
