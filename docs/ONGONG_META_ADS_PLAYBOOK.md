# Ong Ong Crystal — Meta Ads 投放决策手册（Playbook）

> 给 Claude Code / Dashboard 读取用。
> 内容来自 2026 年 12 月 SS2 与 Kepong 两间门市的实际投放、数据分析与调整经验。
> 最后更新：2026-12-22

---

## 0. 最高原则（必须遵守）

1. **只给建议，不直接执行。** 任何「关广告、开广告、改预算、上新广告、发布草稿」都要先列出清单，等 Jerome 明确回复「确认 / OK / 执行」才动手。用户问「是不是可以关了？」也只是问题，不是授权。
2. **执行后一定要从系统读回来确认**（读 live 状态、预算），不要只看写入回执。
3. **独立判断，不盲从。** 用户的提议如果数据不支持，要直接说出来并给理由。
4. **最终目标是门市业绩，不是 message 成本。** 每间门市月业绩目标 **RM200k 以上**。message 便宜不代表有人到店、有人买。
5. **不要问不重要的问题。** 只在会影响结果的地方（数字是否属实、预算、关/开广告）才问。

---

## 1. 账户资料

| 项目 | SS2 | Kepong |
|---|---|---|
| Ad account ID | `493847144423667` | `1107977389364178` |
| Facebook Page ID | `534969109689554`（Ong Ong Crystal - SS2） | `113495554438422`（Infinity Crystal Wholesale Supply） |
| Instagram user ID | `17841470824431940` | `17841449819218823` |
| WhatsApp | 010-2033369 | 016-2813142 |
| 地址 | 102 Jalan SS2/75, PJ 47300 | No.50-G, Jalan Ambong 1, Kepong Baru, 52100 KL |
| 营业时间 | 10am–8pm | 12pm–10pm（星期二至 8pm） |
| 主力 Campaign（新 ad set 放这里） | `120250593547210691` | `120251201798570219` |
| 广告主认证 ID（regional_regulation_identities，beneficiary 与 payer 相同） | `3252940198229992` | `1189776307065839` |
| Broad 地区 | 4 州：Johor(2537)、Sarawak(2546)、Selangor(2547)、KL(2549) | 5 州：上面 4 州 + Penang(2545) |

**标准 ad set 设定（两间都一样）**
- Objective：Engagement；optimization_goal = `CONVERSATIONS`；destination_type = `WHATSAPP`；billing_event = `IMPRESSIONS`
- promoted_object = `{"page_id": "<该门市 Page ID>"}`
- targeting：`age_min 25`、`age_range [30,50]`（只是建议，不是硬限制）、`locales [20,21,22]`（中文）、Advantage+ Audience 开着（`advantage_audience: 1`）、location_types `["home","recent"]`
- **ABO**：每个 ad set 自己的预算，一个素材一个 ad set（方便测试与比较）
- 按钮：`WHATSAPP_MESSAGE`，link `https://api.whatsapp.com/send`

---

## 2. 预算规则

| 月份 | 每间门市月预算（不含 SST） | 约每天 |
|---|---|---|
| 12 月 | RM3,500，**可接受到 RM3,600** | ~RM113–116 |
| 1 月 | RM4,000 | ~RM129 |
| 一般月份 | RM3,000 | ~RM97 |

- **不用刻意压低预算**，花到上限范围内是 OK 的。
- **业绩提早突破 RM200k → 可以考虑追加预算**（老板授权），但仍需 Jerome 确认。
- Meta 报表的花费不含 SST，直接跟上限比较。
- Meta 某一天可能花到预算的 1.75 倍，但一星期平均会回到预算，不用紧张单日超支。

**月底预测公式**（每次调整预算前都要算）：
```
预计月总花费 = 本月已花（到昨天） + 今天剩余估计 + 剩余天数 × 当前每天总预算
```
- 超过 RM3,600 → 建议降或关一支。
- 低于 RM3,400 → 有空间加新测试或给赢家加预算。

---

## 3. 衡量指标

| 指标 | API 字段 | 用途 |
|---|---|---|
| 花费 | `amount_spent` | |
| Message 数 | `actions:onsite_conversion.messaging_conversation_started_7d` | 主要结果 |
| 每个 message 成本 | 花费 ÷ message 数（自己算） | **主要判断指标** |
| CPM（每千次曝光） | `cpm` | 曝光贵不贵；新广告通常偏贵 |
| CTR | `ctr` | 素材抓不抓人；< 2.5% 是警讯 |
| Frequency | `frequency` | 重复看到次数；> 2 要留意疲乏 |

- Attribution 设定是 `1d_view_7d_click`（报表显示），ad set 设定 7-day click。
- **真正的 KPI**：追踪码带来的到店人数与成交金额（见第 8 节）。

---

## 4. 判断规则（核心）

### 4.1 判断要看多少天的数据

| 情况 | 看多少天 |
|---|---|
| **RM15/天的小广告** | **5–7 天的总数**才决定关不关（3 天只有 2–6 个 message，多 1 个少 1 个成本差很多） |
| 只看 3 天就很明显（每个 message > RM25，或 0 个 message 且花了 > RM35） | 可以马上建议关 |
| 刚加/减预算的广告 | 3 天后判断，3 天内不要再动 |
| 新广告头 1–2 天 | **不下结论** |

> 教训：12 月「新洞到货」3 天是 RM23.08（差点建议关），接下来 3 天变成 RM7.41。小预算看短期会误判。

### 4.2 每个 message 成本的门槛

| 每个 message | 判断 | 建议 |
|---|---|---|
| ≤ RM7 | 赢家 | 可以考虑 +20% 预算 |
| RM7–12 | 正常 | 保留 |
| RM12–15 | 边缘 | 两支在比较时，关比较贵的那支；否则再观察 2 天 |
| > RM15（5–7 天总数） | 太贵 | 建议关掉 / 换素材 |

**销售回馈优先**：如果 sales 说某追踪码有顾客到店成交，即使成本偏高也先保留。

### 4.3 加预算 / 降预算

- **加预算**：一次最多 **+20%**，加完 3 天不动。
- **降预算**：一次 20–30% 以内通常不会让 Meta 重新学习；每个 message 成本通常不变或更低，只是 message 总数变少。
- **退回线（加了预算后变差就退回原本预算）**：
  - SS2：两支龙蛋加预算后，如果每个 message > RM7 → 退回原预算
  - Kepong：29 Aug 黄金恐龙蛋 > RM4.80、30 Sep 黄金恐龙蛋 > RM5.00、手串1 > RM5.80（退回 18）
- **观察到的规律**：Kepong 老广告加预算后常常变贵（受众接近饱和），**要多拿 message 靠新素材，不是加预算**。

### 4.4 素材疲乏的讯号

- 每个 message 成本**连续 3 期变贵**（例：手串3nv RM9.09 → 11.15 → 17.76）
- CTR 掉到 2.5% 以下
- CPM 是同类的 2 倍
- 同一支影片在两个户口同时跑，**两边同一天一起掉** → 很可能同一批人看太多次

出现 2 个以上 → 建议换新素材。

### 4.5 预算结构（组合）

- **赢家（主力）**：占 **40–60%**，不要超过太多，不然客群会变单一。
- **测试位**：同时最多 2–3 个，每个 RM15。
- **按顾客需求分组，避免全部是同一类产品**：

| 顾客需求 | 例子 | 角色 |
|---|---|---|
| 招财、高客单 | 黄晶龙蛋、炮筒、水晶洞 | 赚钱主力 |
| 入门、个人运势 | 手串、五行/本命水晶 | 带新客 |
| 季节 | 新年炮筒、大扫除、新年送礼 | 新年前最有效 |
| 信任/到店 | 探店 | 让没来过的人愿意来 |

> 12 月的教训：龙蛋占 SS2 预算 66%，message 不少但门市客群变单一、业绩放缓。

### 4.6 两支素材比较（A/B）

- 各开**独立 ad set**（同一个 ad set 里 Meta 会很快把钱给一支，比较不出来）
- 预算一样、受众一样、**用不同追踪码**
- 从**同一天**开始看同样 5 天
- 一支便宜 **30% 以上** → 留便宜的；差不多 → 两支都留，看哪个追踪码成交比较多

---

## 5. 标准分析流程

1. 拉两个户口的 ad set 数据（花费、message、CPM、CTR、frequency），通常看最近 3 天 + 最近 5–7 天。
2. 读目前每个 ad set 的预算与状态（有没有人手动改过）。
3. 算每个 message 成本、两间门市的总成本，跟上一期比较。
4. 按第 4 节规则逐支判断：赢家 / 正常 / 边缘 / 太贵 / 太早。
5. 算月底预测花费（第 2 节）。
6. 找跨广告的规律（素材疲乏、两户口同时掉、加预算后变贵等）。
7. 输出建议表：每一项写清楚「广告名称、现在 → 建议、原因（附数字与日期）」，**等确认**。
8. 确认后执行 → 读回系统确认 → 回报。

**输出格式**：表格为主（广告｜预算｜花费｜message｜每个 message｜判断），重点用一句话讲完，最后列「等你确认的项目」。全部中文。

---

## 6. 广告文案规则

每一篇文案都用这个 prompt 的要求来写：

> 请帮我的以下的视频脚本，写一篇 Facebook 广告文案。我要吸睛，高转化，确保有痛点，有提供解决方案。我很注重开头前两句的 hook。也要根据 Meta Andromeda 前面就给到我精准受众人群。

**结构**
1. 前两句：点名精准受众（含地区，例「PJ / Klang Valley …的你」「KL / Kepong …的你」）＋痛点或好奇
2. 痛点 2–3 点（😵 / ❌）
3. 解决方案（✅，只用影片里真实的卖点）
4. 寓意：风水功效一律写「寓意」「有助」，**不保证结果**
5. 信任：天然水晶保障、假一赔十、外州视频看货、全马邮寄
6. CTA：具体动作（传生日日期、告诉我们摆放位置和预算、预约到店）
7. 分行资料：广告带去哪间门市，那间放第一
8. 另附 Headline 与 Message template（追踪码 + 3–4 个常见问题）

**禁止 / 要确认**
- 不用名人名字
- 绝对用语（「最全」「全马唯一」「保证发财」）要提醒用户有被检举风险
- **年数要一致**：目前影片里出现过 15 年、16 年、20 年，上之前要用户确认
- 84,000+ 顾客、免费五行、免费上门看摆位等承诺 → 先确认属实与条件
- 用户自己提供文案时，照用，不要改字（明显错字可以改，但要说明）

---

## 7. 素材检查清单（上广告前）

- [ ] **结尾门市对不对**：SS2 广告结尾要是 SS2 地址与 010-2033369；Kepong 要是 Kepong 地址与 016-2813142（12 月曾有 SS2 广告结尾放了 Kepong 地址）
- [ ] 开头 3 秒有没有产品画面（产品先出现的素材表现明显较好；人先讲理论的表现较差）
- [ ] 年数、顾客人数等数字是否跟其他广告一致
- [ ] 年份字眼会不会很快过时（例：新年后「2026」→ 用「2026–2027」）
- [ ] 同一支影片是否已经在另一个户口跑（会抢同一批人）

---

## 8. 追踪码（Message template 欢迎讯息里）

格式：门市字母 + 类别缩写 + 序号 + `DM/B`，例 `STD03DM/B`。

| 码 | 门市 | 广告 |
|---|---|---|
| SSC03 | SS2 | 手串3（已关） |
| SSC04 | SS2 | 手串1（12/11） |
| STD02 | SS2 | UGC 探店（已关） |
| STD03 | SS2 | 探店 AMD4（12/21） |
| SPT01 | SS2 | 炮筒（12/16） |
| SPT02 | SS2 | 炮筒2（12/21） |
| KTD02 | Kepong | UGC 探店（已关） |
| KTD03 | Kepong | 探店N2（12/15） |

- 每支新广告都要 **Create new** template，不要改旧的（旧 template 可能连着其他广告）。
- **要 sales 每天记录**：追踪码｜PM 人数｜约到店人数｜成交金额。有了这张表才能按成交分预算。

---

## 9. 技术注意事项（API / MCP）

- **Draft mode**：改预算会先进草稿（`is_draft: true`），要用 `ads_activate_entity` 并只传那个 ad set 的 `object_ids` 发布。**不要发布 SS2 草稿里 9 月前留下的旧广告。**
- 暂停（只传 `{"status":"PAUSED"}`）会直接生效，之后**不要**再 activate。
- 新 ad set 必须带 `regional_regulation_identities`（见第 1 节），否则报 "Advertiser is missing"。
- 新 WhatsApp ad set **不要传 `attribution_spec`**（7-day click 会报 "Attribution window is invalid"），用默认即可。
- `ads_duplicate_entity` 在 SS2 户口有时不能用 → 用 create 工具重建（不会完全一样）。
- **Message template / 欢迎讯息 API 设不了**，要用户在 Ads Manager 加。
- Ads Manager 画面没更新时，用户打的文案可能没存到 → 发布后要读 creative 的 `body` 确认。
- **影片上传**：
  - Jerome 已在 claude.ai 允许 `rupload.facebook.com`、`drive.google.com`、`drive.usercontent.google.com`
  - 流程：Drive 分享连结（任何人可看）→ `curl https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t` 下载 → `ads_create_upload_url` → curl 上传 → `ads_finalize_upload` → 等 `video_status = ready` → 建 creative
  - Google Drive 连接器本身只能下载 10MB 以下的文件
- 同一支影片已在户口里的话，可以直接重用 `video_id`（先比对长度）。

---

## 10. 目前广告状态（2026-12-22）

### SS2（每天 RM104，12 月预计 ~RM3,330）
| Ad set | ID | 每天 | 备注 |
|---|---|---|---|
| 22 Aug 黄晶龙蛋厉害 (SS2) | 120250690343050691 | 22 | 主力，12/21 由 31 降 |
| 3 Dec 黄晶龙蛋新版 (Broad) | 120251100439410691 | 22 | 主力，12/21 由 28 降 |
| 11 Dec 手串1 (Broad) | 120251209502380691 | 15 | 12/21 CTR 掉到 1.15%，留意 |
| 16 Dec 炮筒 (Broad) | 120251276282400691 | 15 | SPT01，跟炮筒2 比较 |
| 21 Dec 炮筒2 (Broad) | 120251336950150691 | 15 | SPT02，12/27 比较结果 |
| 21 Dec 探店AMD4 (Broad) | 120251338540720691 | 15 | STD03 |

### Kepong（每天 RM110，12 月预计 ~RM3,470）
| Ad set | ID | 每天 | 备注 |
|---|---|---|---|
| 29 Aug 黄金恐龙蛋 | 120250557444560219 | 22 | 12/22 由 26 退回（12/14 加到 26 后每个 message RM3.85 → RM6.14）；退回线 RM4.80 |
| 3 Aug 手串1 | 120249941260010219 | 22 | 12/21 CTR 掉到 1.18%，留意；退回线 RM5.80 |
| 30 Sep 黄金恐龙蛋 | 120250995667870219 | 18 | 退回线 RM5.00 |
| 14 Oct 铜发 | 120251202468910219 | 18 | 最近最好 |
| 1 Dec 新洞到货 (Broad) | 120251995032740219 | 15 | 波动大，看 5–7 天 |
| 15 Dec 探店N2 (Kepong) | 120252227802920219 | 15 | KTD03 |

### 待办
- 12/24：检查两间（龙蛋降预算后、两支新广告、手串1 是否持续疲乏）
- 12/25：检查 Kepong 29 Aug 黄金恐龙蛋退回 RM22 后，每个 message 有没有回到 RM4.80 以下
- 12/27：炮筒 vs 炮筒2 比较，留一支
- 待上：大扫除（SS2，需确认影片里的「15 年」「84,000+」）
- 需要的素材：新的手串素材（防手串1 疲乏）、产品照片做图片广告、新年送礼角度
- 需要 Jerome 提供：两间门市 12 月到目前的业绩（判断是否追加预算）

---

## 11. 给 Dashboard 用的门槛设定（JSON）

```json
{
  "accounts": {
    "SS2":    {"ad_account_id": "493847144423667",  "page_id": "534969109689554", "regions": [2537, 2546, 2547, 2549]},
    "Kepong": {"ad_account_id": "1107977389364178", "page_id": "113495554438422", "regions": [2537, 2545, 2546, 2547, 2549]}
  },
  "monthly_budget_myr": {"2026-12": {"target": 3500, "max_ok": 3600}, "2027-01": {"target": 4000}, "default": {"target": 3000}},
  "sales_target_per_store_myr": 200000,
  "cost_per_message_myr": {"winner_max": 7, "normal_max": 12, "borderline_max": 15},
  "decision_window_days": {"small_budget_adset": [5, 7], "after_budget_change": 3, "new_ad_no_judgement": 2},
  "instant_kill": {"cost_per_message_gt": 25, "zero_message_spend_gt": 35},
  "budget_change": {"max_increase_pct": 20, "safe_decrease_pct_max": 30},
  "fatigue_signals": {"ctr_lt_pct": 2.5, "frequency_gt": 2, "cpm_vs_median_gt_x": 2, "consecutive_worse_periods": 3},
  "portfolio": {"winner_share_pct": [40, 60], "max_test_slots": 3, "test_daily_budget_myr": 15},
  "ab_test": {"window_days": 5, "winner_if_cheaper_pct": 30},
  "rollback_lines_myr": {
    "Kepong:29 Aug 黄金恐龙蛋": 4.80,
    "Kepong:30 Sep 黄金恐龙蛋": 5.00,
    "Kepong:3 Aug 手串1": 5.80,
    "SS2:龙蛋两支": 7.00
  },
  "require_user_confirmation_before_any_change": true
}
```
