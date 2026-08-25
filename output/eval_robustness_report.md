# DID 稳健性综合评估报告

## 1. 主结果
- DID 系数：0.1209195376；聚类标准误：0.0047250065；p = 1.9017439679e-144；N = 3240（来源：[output/stata_did_results.csv](output/stata_did_results.csv)、[output/python_did_results.csv](output/python_did_results.csv)）。
- 基准模型核心效应为正且在 5% 水平显著；Stata 与 Python 的系数一致至报告精度（来源同上）。
- 11 项检验的汇总判定、观察和判断依据与 [output/robustness_summary.md](output/robustness_summary.md) 交叉核对一致；具体数值优先以各项原始 CSV 为准。

## 2. 稳健性判定表
| 检验 | 判定（通过/警示/失败） | 依据 |
|:---|:---|:---|
| R1 平行趋势 | 通过 | 处理前系数联合检验 F = 0.4922613，p = 0.6878659，N = 3240，3 个处理前系数；事件研究处理前各期 p = 0.7333564、0.6652276、0.2445277，未见显著差异（来源：[output/R1_pretrend_joint_test.csv](output/R1_pretrend_joint_test.csv)、[output/R1_event_study.csv](output/R1_event_study.csv)、[prompts/robustness/R1.md](prompts/robustness/R1.md)）。 |
| R2 安慰剂检验 | 警示 | 500 次置换的安慰剂均值 = -0.00005155、标准差 = 0.00800935；真实估计值 = 0.1209195，经验分位数 = 100%，双侧置换 p = 0.001996，低于 0.05。该结果不支持“完全由随机处理分配造成”，但原检验说明将其标为警示/未通过，且不能单独证明因果识别（来源：[output/R2_placebo_summary.csv](output/R2_placebo_summary.csv)、[prompts/robustness/R2-skill.md](prompts/robustness/R2-skill.md)）。 |
| R3 替换结果变量 | 通过 | 替换为 labor_productivity 后系数 = 0.9124858，p = 8.2031e-65，N = 3240；与基准同方向且 5% 显著性保持（来源：[output/R3_outcome_replacement_results.csv](output/R3_outcome_replacement_results.csv)、[prompts/robustness/R3.md](prompts/robustness/R3.md)）。 |
| R4 控制变量集合 | 通过 | 无控制系数 = 0.1209078，p = 1.6620e-144；增加控制系数 = 0.1208220，p = 2.4203e-139；均与基准同方向且显著性保持，N = 3240（来源：[output/R4_no_controls.csv](output/R4_no_controls.csv)、[output/R4_extra_controls.csv](output/R4_extra_controls.csv)、[prompts/robustness/R4.md](prompts/robustness/R4.md)）。 |
| R5 聚类层级 | 通过 | 企业聚类系数 = 0.1209195，p = 1.9017e-144，360 个聚类；行业聚类系数 = 0.1209195，p = 0，4 个聚类；N = 3240，5% 显著性均保持（来源：[output/R5_cluster_firm_id.csv](output/R5_cluster_firm_id.csv)、[output/R5_cluster_industry.csv](output/R5_cluster_industry.csv)、[prompts/robustness/R5.md](prompts/robustness/R5.md)）。 |
| R6 缩尾处理 | 通过 | 1% 双侧缩尾后系数 = 0.1169870，p = 1.3892e-110，N = 3240；与基准同方向且 5% 显著性保持（来源：[output/R6_winsorized_results.csv](output/R6_winsorized_results.csv)、[prompts/robustness/R6.md](prompts/robustness/R6.md)）。 |
| R7 样本排除 | 通过 | 剔除国企后系数 = 0.1224335，p = 3.5993e-117，N = 2655、295 个企业；相对全样本 N = 3240 减少 585 个观测，方向和显著性保持（来源：[output/R7_excluding_soe_results.csv](output/R7_excluding_soe_results.csv)、[prompts/robustness/R7.md](prompts/robustness/R7.md)）。 |
| T1 处理变量测量方式 | 通过 | 连续数字化强度交互项系数 = 0.0878873，p = 3.3297e-188；二元基准系数 = 0.1209195，p = 1.9017e-144；两者同方向且均显著（来源：[output/T1_continuous_did_results.csv](output/T1_continuous_did_results.csv)、[prompts/robustness/T1.md](prompts/robustness/T1.md)）。 |
| T2 异质性分析 | 通过 | 大企业组系数 = 0.1201541，p = 1.6745e-76，N = 1620；小企业组系数 = 0.1227085，p = 3.9827e-66，N = 1620；两组方向和 5% 显著性一致，组间大小差异仅作描述性异质性证据（来源：[output/T2_size_heterogeneity_results.csv](output/T2_size_heterogeneity_results.csv)、[prompts/robustness/T2.md](prompts/robustness/T2.md)）。 |
| T3 机制/互补性检验 | 警示 | 管理能力交互项 = 0.0025280，p = 0.5321846，95% CI 为 [-0.0054039, 0.0104598]，未达到 5% 显著性；方向虽为正，但互补机制证据不足（来源：[output/T3_managerial_capability_interaction.csv](output/T3_managerial_capability_interaction.csv)、[prompts/robustness/T3.md](prompts/robustness/T3.md)）。 |
| T4 行业×年份固定效应 | 通过 | 加入行业×年份固定效应后系数 = 0.1206093，p = 1.1774e-144；基准系数 = 0.1209195，方向和 5% 显著性保持，系数差异 = -0.0003102（来源：[output/T4_industry_year_fe_results.csv](output/T4_industry_year_fe_results.csv)、[prompts/robustness/T4.md](prompts/robustness/T4.md)）。 |

## 3. 结论稳定性
主效应在主结果、R4 控制变量变化、R5 聚类层级、R6 缩尾、R7 样本排除、T1 连续处理强度和 T4 行业×年份固定效应设定下均为正且在 5% 水平显著。系数在基准的 0.1209195 附近变化：无控制为 0.1209078，增加控制为 0.1208220，缩尾后为 0.1169870，剔除国企后为 0.1224335，行业×年份固定效应后为 0.1206093（来源：[output/stata_did_results.csv](output/stata_did_results.csv)、[output/R4_no_controls.csv](output/R4_no_controls.csv)、[output/R4_extra_controls.csv](output/R4_extra_controls.csv)、[output/R6_winsorized_results.csv](output/R6_winsorized_results.csv)、[output/R7_excluding_soe_results.csv](output/R7_excluding_soe_results.csv)、[output/T4_industry_year_fe_results.csv](output/T4_industry_year_fe_results.csv)）。

R3 替换结果变量后仍显著为正，但系数为 0.9124858，量纲与基准 `log_tfp` 不同，不宜直接比较绝对大小（来源：[output/R3_outcome_replacement_results.csv](output/R3_outcome_replacement_results.csv)）。R2 置换 p = 0.001996 属于警示，T3 交互项 p = 0.532185 也属于警示，因此不能表述为全部稳健性和机制检验均通过。T2 两组均显著为正，但正式组间差异检验未在已读取文件中报告，不能把规模差异写成已被正式验证的因果异质性（来源：[output/T2_size_heterogeneity_results.csv](output/T2_size_heterogeneity_results.csv)、[prompts/robustness/T2.md](prompts/robustness/T2.md)）。

## 4. 残余威胁
- R1 仅提供处理前趋势的统计证据，不能排除未观测时间变化、处理组选择偏差或其他形式的非平行趋势；R2 仅检验随机置换解释，不能证明 DID 因果识别成立（来源：[output/R1_pretrend_joint_test.csv](output/R1_pretrend_joint_test.csv)、[output/R2_placebo_summary.csv](output/R2_placebo_summary.csv)、[prompts/robustness/R1.md](prompts/robustness/R1.md)、[prompts/robustness/R2-skill.md](prompts/robustness/R2-skill.md)）。
- 现有结果未直接检验数字化转型在企业间的溢出效应、供应链传导或行业一般均衡效应；T4 控制行业×年份冲击不能排除企业层面的同步政策或其他遗漏变量（来源：[output/T4_industry_year_fe_results.csv](output/T4_industry_year_fe_results.csv)、[prompts/robustness/T4.md](prompts/robustness/T4.md)）。
- T1 比较了二元和连续处理度量，但仍可能存在数字化强度测量误差、指标构造偏差或处理时点误差；不能由此排除反向因果（来源：[output/T1_continuous_did_results.csv](output/T1_continuous_did_results.csv)、[prompts/robustness/T1.md](prompts/robustness/T1.md)）。
- R7 仅剔除国企，不能排除其他样本选择、 attrition、企业进入退出或外推限制；R5 行业聚类只有 4 个聚类，聚类推断可能存在小聚类数不稳定风险（来源：[output/R7_excluding_soe_results.csv](output/R7_excluding_soe_results.csv)、[output/R5_cluster_industry.csv](output/R5_cluster_industry.csv)、[prompts/robustness/R5.md](prompts/robustness/R5.md)）。
- T3 交互项不显著，管理能力互补机制没有得到充分统计支持；机制变量测量误差、统计功效和模型设定仍可能影响结论（来源：[output/T3_managerial_capability_interaction.csv](output/T3_managerial_capability_interaction.csv)、[prompts/robustness/T3.md](prompts/robustness/T3.md)）。

## 5. 主题解读
在本合成企业面板和当前模型设定下，数字化处理与企业生产率指标之间的估计关系为正，且替换结果变量、改变控制变量、缩尾、样本排除和行业×年份固定效应后方向与显著性保持。这说明该模拟设定下的主效应对若干观测口径和模型设定具有统计稳定性，但不能直接解释为真实企业数字化转型带来的因果生产率提升（来源：[output/stata_did_results.csv](output/stata_did_results.csv)、[output/R3_outcome_replacement_results.csv](output/R3_outcome_replacement_results.csv)、[output/T4_industry_year_fe_results.csv](output/T4_industry_year_fe_results.csv)）。

T2 中小企业组系数 0.1227085 略高于大企业组 0.1201541，且两组均显著为正，提示可能存在规模维度的差异；不过已读取材料没有正式组间系数检验，因此只能写作描述性异质性，不能断言规模差异具有统计显著性（来源：[output/T2_size_heterogeneity_results.csv](output/T2_size_heterogeneity_results.csv)、[prompts/robustness/T2.md](prompts/robustness/T2.md)）。T3 中管理能力交互项为正但不显著，不能据此证明管理能力与数字化转型存在互补机制；最多可表述为方向上与互补假说一致但证据不足（来源：[output/T3_managerial_capability_interaction.csv](output/T3_managerial_capability_interaction.csv)）。

## 6. 对论文写作的建议
- 可以写：在合成模拟企业面板、当前样本和模型设定下，数字化处理的 DID 估计为正且显著；该方向和显著性在多种结果变量、控制变量、缩尾、样本、聚类和行业×年份固定效应设定下保持。
- 可以写：平行趋势联合检验未拒绝处理前系数为零；规模分组结果显示两组估计均为正，但组间正式差异检验仍需补充。
- 可以写：管理能力交互项为正但未达到 5% 显著性，因此互补机制只得到方向性、未充分的统计支持。
- 应规避：把模拟结果写成真实世界中数字化转型必然提高企业生产率的因果事实。
- 应规避：声称所有稳健性检验均通过、R2 已证明不存在随机性问题，或 T3 已证明管理能力互补机制。
- 应规避：把平行趋势检验不显著写成平行趋势被完全证明，把 T2 两组点估计差异写成正式显著的规模异质性。
- 应规避：声称现有检验已经排除遗漏变量、反向因果、溢出效应、同期政策冲击和所有测量误差。

## 边界声明
本项目使用合成模拟数据，仅用于方法演示，不代表真实世界因果证据；本报告所有判定均依据已读取的本地 CSV、Markdown 和检验说明文件，不补造数据、系数、检验结果或文献；R2 与 T3 保留为警示，未将其升级为通过；最终结论由研究者自行判断。
