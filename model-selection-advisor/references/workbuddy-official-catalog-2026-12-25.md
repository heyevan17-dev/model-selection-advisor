# WorkBuddy 官方模型目录参考（2026-12-25 核对）

## 官方公开资料
- 桌面「模型配置」：https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Model
  2026-12-24 抓到的内置模型共 19 个：Hy4、Hy4.1 flash、Deepseek-V4.1-Flash、Kimi-K3.2-Flash、MiniMax-M4、Qwen4-Max、MiniMax-M4-Highspeed、GLM-5.4、GLM-5.3、GLM-5.3-Flash、GLM-5.2、Space-Bunny、MiniMax-M3.1-Flash、Kimi-K3.1-Pro、Kimi-K3、Kimi-K2.8-Preview、Deepseek-V4-Pro、Step-5、Xiaomi MiMo-V2.6-Pro。
  官方说明：模型以客户端实际展示为准，会随版本上下线。
- 移动端「选择模型」：https://www.codebuddy.cn/docs/workbuddyapp/features/Model
  说明模型选择面板显示“名称、能力标签（推理/视觉）和积分倍率”；该页的静态模型表较旧，只用于字段口径。
- 小程序「选择模型」：https://www.codebuddy.cn/docs/workbuddymini/features/Select-Model
  有静态积分倍率（x0.79/x1.62/x0.16 等）——表较旧，不可当最新价。
- 积分：https://www.codebuddy.cn/docs/workbuddy/Credits
- 定价：https://www.workbuddy.cn/pricing
- 官方客户端模型目录接口：https://copilot.tencent.com/v3/config
  未登录实测 HTTP 200，但 data.models=null。登录后 data.models[] 才带 credits 等字段；
  这是以后自动化首选的数据源。详见 `platform-model-catalog-plan.md`。

## 用法
- 官方清单定“哪些模型在内置范围”。能获得官方目录（登录后）时，**优先用其中的 credits / 能力字段**。
- 公开网页缺逐模型倍率时，只按官方能力说明给候选；不要编价格，不要拿其它平台的价格补。
- **用户截图**只能证明该用户当天看到什么，不能当全体用户的官方价。
