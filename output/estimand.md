# 识别目标 estimand.md

> 数据来源：data/raw/digital_transformation_firm_panel.csv（课堂合成模拟数据，seed=2026）

| 项目 | 内容 |
|:---|:---|
| 处理组 | `treated=1` 的企业，即 `adoption_year=2020`，2020年开启数字化转型的企业 |
| 对照组 | `treated=0` 的企业，即 `adoption_year=9999`，全程未发生数字化转型的企业 |
| 处理时间 | 2020年统一启动处理，单期处理（非交错DID）；样本时间区间2016‑2024 |
| 目标估计量 | ATT（处理组平均处理效应）：数字化转型对已转型企业全要素生产率（log_tfp）的平均影响 |
| 基准回归方程 | log_tfp = β0 + β1·digital + β2·capital_intensity + β3·export_share + β4·soe + α_i + λ_t + ε_it |
| 核心解释变量 | `digital`（0/1，企业i在t年是否已开启数字化转型） |
| 控制变量 | capital_intensity（资本密集度）、export_share（出口占比）、soe（国企虚拟变量） |
| 固定效应 | 企业固定效应（firm_id）、年份固定效应（year） |
| 标准误 | 聚类到 firm_id |
| 关键识别假设 | 1. 平行趋势：无干预时处理组与对照组log_tfp变化趋势平行；2. 无预期效应；3. 无溢出效应（SUTVA） |
| 主要识别威胁 | 1. 行业‑时间共同冲击混淆；2. 企业自选择进入数字化转型；3. 变量测量误差；4. 样本选择问题 |
| 样本规模 | 360家企业 × 9年 = 3240个观测值 |
| 行业 | electronics, machinery, textile, chemicals |
| 区域 | coastal, central, western |

> ⚠️ 边界声明：本数据为课堂合成模拟数据（seed=2026），所有回归结果仅用于演示DID方法流程，**不能作为真实世界数字化转型与企业TFP之间的因果证据**。
