# 平台模型目录 / 费用数据的正式来源方案（2026-12-25）

用户指出：不能靠每次让用户截图。以下是替代主方案。截图只保留为“个别账号 + 个别客户端”的
补证，不再作为数据库主来源。

## 已核到的官方入口

| 平台 | 页面 | 拿得到什么 | 拿不到什么 |
|---|---|---|---|
| WorkBuddy 桌面 | https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Model | 内置模型清单（19 个名）、模型说明、模型配置/自定义规则 | 该页没有逐模型积分倍率 |
| WorkBuddy 移动端 | https://www.codebuddy.cn/docs/workbuddyapp/features/Model | 模型名称、能力标签（推理/视觉）、推荐场景；并说明“模型选择面板显示积分倍率” | 官方静态表没有完整的最新倍率 |
| WorkBuddy 小程序 | https://www.codebuddy.cn/docs/workbuddymini/features/Select-Model | 模型、能力标签、积分消耗（如 x0.79 / x1.62 / x0.16） | 表较旧，不含 K3.2 Flash 等最新模型 |
| WorkBuddy 积分 | https://www.codebuddy.cn/docs/workbuddy/Credits | 积分如何消耗、任务复杂度影响 | 无逐模型价目 |
| WorkBuddy 定价 | https://www.workbuddy.cn/pricing | 套餐与积分额度 | 无逐模型倍率 |
| WorkBuddy 模型目录接口（官方客户端在用） | https://copilot.tencent.com/v3/config | 登录后 `data.models[]` 每项有 `id/name/description/credits/maxInputTokens/contextWindow/reasoning/supportsImages/supportsReasoning/supportsToolCall/vendor` | 不带登录凭证只回 `models:null`（实测 HTTP 200）。`credits` 形如一串 `x0.34 credits`。 |

我们实测（2026-12-25，UA 是 WorkBuddy 客户端三段式 UA，无凭证）：`GET /v3/config` → 200，
`data.models: null`。说明这个目录在官方客户端登录后才返回；官方公开 HTML 文档没有 19 个
当前桌面模型的全部倍率。这是数据获取的真实难点，不能假装公开网页有。

## 采集方案（不是截图）

1. **主路**：做一个 host adapter，在用户已登录的 WorkBuddy 里，通过它自己的只读目录响应
   拿到 `/v3/config` 的 `data.models[]`（尤其 `credits`、`supportsImages`、`supportsToolCall`、
   `contextWindow`、`reasoning.supportedEfforts`）。不读/存用户密码或外泄 token；周包只保存
   字段和抓取时间。若宿主不提供这个桥，就把该格标 gap，不能退回猜。
2. **公开官网页**：每周抓官方 Model / 移动端 / 小程序 / 积分 / 定价 / 更新日志（带抓取时间和
   页面 checksum）。用它们给：模型名字、能力标签、官方定价规则、上下线。哪些页面滞后
   就标滞后，不能用老页面覆盖当前模型。
3. **差异检测**：新 id / 新倍率 / 锁头/可用范围变化 / 下架：自动进“新模型观察”并提醒，人
   工确认后才进入推荐。
4. **截图**：只在 host adapter 暂时不可用时，作为用户账号当天的核验补证（只对该用户），不
   进跨用户全域事实，不作为“唯一来源”。`workbuddy-model-picker-2026-12-25.md` 从今以后
   标 `user_screenshot / account-local`。

## 平台覆盖优先级

- WorkBuddy：先做官方 `v3/config` adapter（最完整）＋公开 docs fallback。
- 豆包工作 / 豆包工作伙伴 / TRAE CN：继续用 M2 官方表和各自的官方“模型管理/计费”页；
  没公开逐模型价就写 gap，不截图补全局。
- 其它 agent 平台：每平台固定登记一个“model catalog URL / API / pricing page”，
  同一套字段 schema，能自动就往周包写，不能就标 gap。

## 和当前 v0.2 的关系

v0.2 先按用户截图把“0.00x Kimi-K3.2-Flash”落到该用户这一天的回答；这部分只能算
**过渡的 account-local 验证**。要让所有用户都能用，必须先实现上面的正式目录接入
（至少 WorkBuddy 的 `/v3/config` adapter）。不能把这句写成已经全面纳入。
