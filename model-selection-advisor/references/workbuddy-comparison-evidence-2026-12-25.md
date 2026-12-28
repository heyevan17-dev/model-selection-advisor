# WorkBuddy 对比事实底账 · GPT-6.3 Astra vs Kimi-K3.2-Flash（2026-12-25）

用途：用户问“到底强在哪”时，必须做同表对比；综合分只能占一行。不能只写黑 Kimi 或只夸 Kimi。

| 看什么 | GPT-6.3 Astra | Kimi-K3.2-Flash | 判读 |
|---|---:|---:|---|
| 综合能力（同版 AA v5.1.1） | 61.5 | 43.0 | GPT 领先，但不是每项都强 |
| 做资料 / 分析（AA-Briefcase v1.1） | 1750 | 1747 | 基本打平（差 3）——不能说 GPT 数据分超强 |
| 写代码（FrontierCode-AA 2.0） | 48.4% | 30% | GPT 明显领先（Kimi：AA 12-21 文章） |
| 英文短篇写作（Lech Mazur，High 档） | 4.254（第 1） | 未核到同项 | 只能说 GPT 这一项有公开好成绩，不要说 Kimi 差 |
| 听音频 | 官方 API：文字/图片/音频输入 | 官方：文字/图片/视频输入 | GPT 官方列了音频输入；Kimi 未标音频 |
| 看视频 | 官方 API 有 video understanding 工具（video_read） | 原生视频输入 | **两边都能看**；方式不同，不能说 Kimi 独占 |
| 读长文件 | 1,050,000 tokens | 1,000,000 | 都百万级，基本平手 |
| 平台花费（WorkBuddy，2026-12-25 菜单） | 4.34x，带皇冠需升级 | 0.00x（可能限时） | Kimi 便宜；这是价格不是能力 |
| 历史均价 / 成本 | AA 测得每任务贵（约$8.07 max） | AA 测得每任务约$1.54 | 不可拿来替代 WorkBuddy 积分价；官方平台价优先 |
| 其他 | 模型不原生生图；OpenAI API 有 image_generation 工具（不是 WorkBuddy 入口） | 模型输出文字；**WorkBuddy 5.13.4 没有生图/生视频入口** | 不要把 API 工具当 WorkBuddy 的入口 |

来源：
- Artificial Analysis, Kimi K3.2 Flash article (2026-12-21): AA-Briefcase 1747 vs GPT 1750; modalities text/image/video; 1M; 277K output tokens per task; FrontierCode 30%.
- Artificial Analysis Intelligence Index v5.1.1 leaderboard (2026-12-24) / BenchGecko mirror: 61.5 vs 43.0.
- OpenAI API model page (developers.openai.com/api/docs/models/gpt-6.3-astra.md): input text/image/audio; context 1,050,000; video_read tool; no image generation endpoint.
- OpenAI announcement & learn: video understanding, audio understanding.
- Kimi official tech blog: 1M context, native image & video input.
- FrontierCode GPT 48.4%: trustthebench GPT-6.3 Astra aggregator (third-party; do not present as official).
- WorkBuddy 12-25 screenshot menu: 4.34x / 0.00x.
- Lech Mazur writing (English short story, high): GPT-6.3 Astra 4.254 first vs 6.2 4.222. No Kimi same item.

不要说：
- 不要写“GPT 在数据分析上碾压 Kimi”——数据是 1750 vs 1747 基本平手。
- 不要写“Kimi 能看视频、GPT 不能”——GPT 有 video_read 工具。
- 不要写“GPT 完全不会图/视频”——它不原生输出图像，但 OpenAI API 有工具；WorkBuddy 当前没有生图入口。
- 不要写“Kimi 没有音频输入所以差”；只写“官方未列音频，先不当用途保证”。
