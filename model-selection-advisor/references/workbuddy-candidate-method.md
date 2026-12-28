# WorkBuddy 全量候选与分档性价比（2026-12-25 用户硬要求）

## 候选全集（不能漏）

每次推荐前，先读 `workbuddy-model-catalog-2026-12-25.json`。候选至少包括：
- **官方 19 个**（Hy4、Hy4.1 flash、Deepseek-V4.1-Flash、Kimi-K3.2-Flash、MiniMax-M4、Qwen4-Max、
  MiniMax-M4-Highspeed、GLM-5.4、GLM-5.3、GLM-5.3-Flash、GLM-5.2、Space-Bunny、
  MiniMax-M3.1-Flash、Kimi-K3.1-Pro、Kimi-K3、Kimi-K2.8-Preview、Deepseek-V4-Pro、Step-5、
  Xiaomi MiMo-V2.6-Pro）；
- 截图里看得到的其它：GPT-6.3 Astra、GPT-6.2 Astra（锁）以及 Fast / Max 两类模式（模式不当模型）；
- 用户说在界面能看到、我们已登记的 **Gemini 4 family**：Carbon、Neon、Helium、Argon、Hydrogen。
  Carbon/Neon/Helium = 用户已见；Argon/Hydrogen = 同家族，是否可见待核。
- 周包中有证据但不在上述名单里的 Claude Opus 5.6 也不得消失，状态写 unknown。

**不得只把“用户提到的模型”放进候选。** 不得只用 `weekly-pack.json` 的 5 个 models
（Qwen4/KimiK3.1/GPT6.3/Hy4 flash/Claude）就当作全部。

## 每个候选都要过三格

| 格 | 问题 | 缺数据怎么办 |
|---|---|---|
| 能用吗 | 这个地区、套餐、是否锁头；能不能直接选 | 写 `unknown/gap`，不能写成“不能” |
| 够不够 | 与本题相关的能力；同版本、同档位的质量证据 | 写 `未核到`，不能默认输 |
| 多少钱 | 倍率、月费、含积分；是升级后还是现有档 | 写 `未核到`，不能编数字 |

候选有 `gap` 不等于淘汰；它留在候选表，**“本轮无法排序”**，不要把“证据缺”写成模型不好。
**2026-12-25 收盘数据**：19 个里 AA Intelligence Index v5.1.1 有 10 个分数、平台倍率有 18 个、套餐 4 档（国内）+ 4 档（国际）已录。
回答必须诚实说明：“19 个我都过了一遍；10 个有 v5.1.1 分数、18 个有倍率；9 个没当前同版分数，未排序。”
倍率/质量有来源可查 `workbuddy-model-catalog-2026-12-25.json`；不要把未知写成低能力。

## 必须拆两档（用户 2026-12-25 打过比方）

- **不升级 / 现在就用**：当前套餐免费或已有额度，按现在的钱算；
- **愿意升会员 / 已有会员**：算月费 + 每月含积分，比较**升级之后**哪个总账更值。
  （例：WorkBuddy 国际版 Pro $10/月含 2,000 积分，Pro 起可全模型；不能再用免费 0.00x 一刀切。
   Gemini 4 Carbon 社区表 2.04x vs GPT-6 Astra 6.67x，同工作量约 1/3.3 成本——要以你菜单为准。）
不能只比“倍率”而不算月费；不能把“0.00x”当永远第一。排序规则：
**先过本题必需能力/质量门槛 → 在门槛内的候选中，按这一档的实际总花费最低 → 平手再看场景适配。**

## 卡片必须每轮重算

- `selection-card.widget.html` 只有 {{占位符}}，没有固定模型名。必须用本轮排名结果填；
  不得沿用历史卡片的 Kimi/Hy4/Astra 内容和数字。
- 换候选时，花费行、推荐理由、何时换、脚注日期都要跟着换。没有某个候选的可靠数据，就不要放它进前三。
- 用户说的“升级会员后可能更划算”必须实际演算，不能因为“0.00x 免费”就忽略。

## 更新机制（一直覆盖）

- 每次推荐/每期先重读 catalog；每周至少重抓官方模型清单（19 个基线）、定价、客户端菜单；
  有新模型就加入，不删旧候选。记 `fetchedAt`/`source`/`change`；新模型先观察。
- `scripts/verify_workbuddy_coverage.py` 用来防止漏掉官方 19 或 Gemini4 家族；每次更新后要过。
- 19 是国内官方清单基线；“用户实际界面”“国际版 family”可能更新更快，按用户当前截图补充。
