# 数据与隐私

- 本 Skill 不包含开发者电脑上的 weekly 快照或 last-seen；安装包里的 `last-seen.json` 为全部 `null`。
- 运行后的状态保存在你自己的电脑：`~/.workbuddy-ai/model-selection-advisor-state/`。不向本仓库上传。
- 周更的中间内容 `weekly-data-<date>.json`、脚本生成的 `weekly-cards/weekly-widget-<date>.json` 与 HTML 片段也只保存在上面这个本机目录；随后由模型把载荷交给 WorkBuddy 的 `show_widget` 在当前对话内渲染，不会自动打开浏览器或上传这些文件。
- 周期采集会访问公开 URL（WorkBuddy 官方 Model/Changelog/定价/Credits、官方或公开新闻/评测页），并可能使用 WorkBuddy 自己的搜索能力。
- 安装包的候选数据含一个 2026-12-25 开发者示例账号菜单观察（无邮箱、无账号标识）；仅供说明，不代表你的账户。
- 没有内置 API key、GitHub token 或其它凭证。
- 想清空已保存的周更状态：删除 `~/.workbuddy-ai/model-selection-advisor-state/` 即可；不会影响 Skill 本身。
