# DID 稳健性综合评估报告

## 1. 主结果
- DID 系数：0.1209195376；聚类标准误：0.0047250065；p = 1.9017439679e-144；N = 3240（来源：[output/stata_did_results.csv](stata_did_results.csv)、[output/python_did_results.csv](python_did_results.csv)）。
- Stata 与 Python 的核心系数在报告精度下相同，主效应为正且在 5% 水平显著（来源同上）。
- R2 本次迭代使用 500 次置换、随机种子 20260822，产物保存于 [output/placebo_iter_v2](placebo_iter_v2)。

## 2. 稳健性判定表
| 检验 | 判定（通过/警示/失败） | 依据 |
|:---|:---|:---|
| R1 平行趋势 | 通过 | 处理前联合检验 F = 0.4922613，p = 0.6878659，N = 3240；3 个处理前系数的 p 值为 0.7333564、0.6652276、0.2445277，未拒绝处理前系数共同为零（来源：[output/R1_pretrend_joint_test.csv](R1_pretrend_joint_test.csv)、[output/R1_event_study.csv](R1_event_study.csv)）。 |
| R2 安慰剂检验 | 警示 | 500 次个体层面处理标签置换的安慰剂均值 = -0.0000515491、标准差 = 0.0080093462；真实估计值 = 0.1209195376，经验分位数 = 100%，双侧置换 p = 0.001996008 < 0.05，真实值处于分布上尾。该检验不支持“完全由随机处理分配造成”，但不能单独证明因果识别（来源：[output/placebo_iter_v2/R2_placebo_summary.csv](placebo_iter_v2/R2_placebo_summary.csv)、[output/placebo_iter_v2/R2_placebo_coefficients.csv](placebo_iter_v2/R2_placebo_coefficients.csv)、[output/placebo_iter_v2/R2_placebo_distribution.png](placebo_iter_v2/R2_placebo_distribution.png)）。 |
| R3 替换结果变量 | 通过 | 替换结果变量后系数 = 0.9124858，p = 8.2031e-65，N = 3240；方向和 5% 显著性保持，但量纲与基准结果不同（来源：[output/R3_outcome_replacement_results.csv](R3_outcome_replacement_results.csv)）。 |
| R4 控制变量集合 | 通过 | 无控制系数 = 0.1209078，p = 1.6620e-144；增加控制系数 = 0.1208220，p = 2.4203e-139；方向和显著性均保持，N = 3240（来源：[output/R4_no_controls.csv](R4_no_controls.csv)、[output/R4_extra_controls.csv](R4_extra_controls.csv)）。 |
| R5 聚类层级 | 警示 | 企业聚类系数 = 0.1209195，p = 1.9017e-144，360 个聚类；行业聚类系数 = 0.1209195，CSV 中 p = 0，只有 4 个聚类。方向和名义显著性保持，但行业聚类数过少，聚类推断可能不稳定，且 p = 0 应视为软件数值边界而非字面上的零（来源：[output/R5_cluster_firm_id.csv](R5_cluster_firm_id.csv)、[output/R5_cluster_industry.csv](R5_cluster_industry.csv)）。 |
| R6 缩尾处理 | 通过 | 1% 双侧缩尾后系数 = 0.1169870，p = 1.3892e-110，N = 3240；方向和 5% 显著性保持（来源：[output/R6_winsorized_results.csv](R6_winsorized_results.csv)）。 |
| R7 样本排除 | 通过 | 剔除国企后系数 = 0.1224335，p = 3.5993e-117，N = 2655、295 个企业；相对全样本减少 585 个观测，方向和显著性保持（来源：[output/R7_excluding_soe_results.csv](R7_excluding_soe_results.csv)）。 |
| T1 处理变量测量方式 | 通过 | 连续数字化强度交互项系数 = 0.0878873，p = 3.3297e-188；二元基准系数 = 0.1209195，p = 1.9017e-144；同方向且均显著，但两者量纲不同（来源：[output/T1_continuous_did_results.csv](T1_continuous_did_results.csv)）。 |
| T2 异质性分析 | 通过 | 大企业组系数 = 0.1201541，p = 1.6745e-76，N = 1620；小企业组系数 = 0.1227085，p = 3.9827e-66，N = 1620；两组均为正且显著，但没有正式组间差异检验，因此组间差异仅作描述性证据（来源：[output/T2_size_heterogeneity_results.csv](T2_size_heterogeneity_results.csv)）。 |
| T3 机制/互补性检验 | 警示 | 管理能力交互项 = 0.0025280，p = 0.5321846，95% CI = [-0.0054039, 0.0104598]；未达到 5% 显著性，互补机制证据不足（来源：[output/T3_managerial_capability_interaction.csv](T3_managerial_capability_interaction.csv)）。 |
| T4 行业×年份固定效应 | 通过 | 加入行业×年份固定效应后系数 = 0.1206093，p = 1.1774e-144；基准系数 = 0.1209195，差异 = -0.0003102，方向和显著性保持（来源：[output/T4_industry_year_fe_results.csv](T4_industry_year_fe_results.csv)）。 |

## 3. 结论稳定性
主效应在 R3、R4、R6、R7、T1 和 T4 的替换结果变量、控制变量、缩尾、样本、处理度量及固定效应设定下均保持正向和 5% 显著；T2 两组点估计也均为正且显著。R3 与基准结果量纲不同，T1 的连续处理强度与二元处理不是同一估计对象，不比较绝对系数大小（来源：上述各项原始 CSV）。

R2 的真实估计值显著处于置换分布上尾，双侧置换 p = 0.001996008，因此该检验标为“警示”：它不支持随机处理标签足以解释基准估计，但这不是因果识别成立的证明（来源：[output/placebo_iter_v2/R2_placebo_summary.csv](placebo_iter_v2/R2_placebo_summary.csv)）。T3 交互项不显著，不能把管理能力互补写成已验证机制；T2 也缺少正式组间检验（来源：[output/T3_managerial_capability_interaction.csv](T3_managerial_capability_interaction.csv)、[output/T2_size_heterogeneity_results.csv](T2_size_heterogeneity_results.csv)）。

## 4. 残余威胁
- 【已检验支持】R1 的处理前联合检验未拒绝无差异，R4、R6、R7、T4 等设定下主效应方向和显著性保持；这些结果提供统计稳定性证据，但不等于完全排除识别威胁（来源：[output/R1_pretrend_joint_test.csv](R1_pretrend_joint_test.csv)、[output/R4_no_controls.csv](R4_no_controls.csv)、[output/R6_winsorized_results.csv](R6_winsorized_results.csv)、[output/R7_excluding_soe_results.csv](R7_excluding_soe_results.csv)、[output/T4_industry_year_fe_results.csv](T4_industry_year_fe_results.csv)）。
- 【已检验支持但有限】R2 不支持基准估计完全由随机处理标签造成；R5 企业聚类结果保持显著。但 R2 不能建立因果识别，R5 行业聚类仅 4 个聚类且 CSV 的 p = 0 为数值边界，均需谨慎解读（来源：[output/placebo_iter_v2/R2_placebo_summary.csv](placebo_iter_v2/R2_placebo_summary.csv)、[output/R5_cluster_industry.csv](R5_cluster_industry.csv)）。
- 【仍遗留】未直接检验企业间溢出、供应链传导、行业一般均衡效应、企业层面同期政策冲击或所有遗漏变量；行业×年份固定效应不能排除这些企业层面的因素（来源：[output/T4_industry_year_fe_results.csv](T4_industry_year_fe_results.csv)）。
- 【仍遗留】T1 改变处理变量度量但不能排除数字化强度测量误差、处理时点误差或反向因果；R7 仅剔除国企，不能覆盖其他样本选择、失访、企业进入退出和外推限制（来源：[output/T1_continuous_did_results.csv](T1_continuous_did_results.csv)、[output/R7_excluding_soe_results.csv](R7_excluding_soe_results.csv)）。
- 【仍遗留】T2 没有正式组间系数检验，T3 交互项不显著；管理能力机制可能受测量误差、统计功效和设定影响，不能据此宣称机制成立（来源：[output/T2_size_heterogeneity_results.csv](T2_size_heterogeneity_results.csv)、[output/T3_managerial_capability_interaction.csv](T3_managerial_capability_interaction.csv)）。

## 5. 主题解读
在合成企业面板、当前样本和模型设定下，数字化处理与生产率指标之间的估计关系为正，并对多种结果变量、控制变量、样本、处理度量和固定效应设定表现出统计稳定性。这支持“在该模拟设计中，数字化处理与生产率指标呈正向统计关联”的谨慎解读，不支持将结果外推为真实企业或政策的因果效应（来源：[output/python_did_results.csv](python_did_results.csv)、[output/R3_outcome_replacement_results.csv](R3_outcome_replacement_results.csv)、[output/T4_industry_year_fe_results.csv](T4_industry_year_fe_results.csv)）。

小企业组点估计略高于大企业组，提示可能存在规模维度差异，但未报告正式组间检验，只能作为描述性异质性。管理能力交互项为正但不显著，最多说明点估计方向与互补假说一致，不能证明“管理能力促进数字化转型提高生产率”的因果机制（来源：[output/T2_size_heterogeneity_results.csv](T2_size_heterogeneity_results.csv)、[output/T3_managerial_capability_interaction.csv](T3_managerial_capability_interaction.csv)）。

## 6. 对论文写作的建议
### 推荐措辞示例
> 在合成模拟企业面板和当前模型设定下，DID 估计为正且显著；该方向和显著性在多种结果变量、控制变量、样本及固定效应设定下保持。

> 处理前联合检验未拒绝处理前系数共同为零；安慰剂置换结果不支持基准估计完全由随机处理标签造成，但不能单独证明因果识别成立。

### 谨慎措辞示例
> 分组结果显示大小企业组的点估计均为正，但由于缺少正式组间差异检验，规模异质性仅作描述性解读。

> 管理能力交互项为正但未达到统计显著性，互补机制获得的证据有限，仍需更多识别和测量支持。

### 禁止措辞示例
> 不得写成“数字化转型必然提高真实企业生产率”或“本研究证明了数字化转型的因果效应”。

> 不得写成“所有稳健性检验均通过”“平行趋势被完全证明”“安慰剂检验证明不存在识别问题”或“管理能力互补机制已经得到验证”。

> 不得声称现有检验已经排除遗漏变量、反向因果、溢出效应、同期政策冲击和所有测量误差，也不得把 p = 0 当作精确的数学零概率（来源：[output/R5_cluster_industry.csv](R5_cluster_industry.csv)）。

## 边界声明
本项目使用合成模拟数据，仅用于方法演示，不代表真实世界因果证据；本报告仅依据本地结果文件进行评估，不编造文献、数据、系数或判定，不修改 `paper/` 或其他研究文件；R2、R5 和 T3 的限制已保留为警示，T2 规模差异未进行正式组间检验；最终结论由研究者自行判断。
