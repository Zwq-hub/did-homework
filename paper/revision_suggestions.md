# 论文修订建议

## 0. 执行说明

本文件依据以下已读取的本地文件形成：

- `paper/main.tex`
- `output/eval_robustness_report.md`
- `output/robustness_summary.md`
- `output/stata_did_results.csv`
- `output/python_did_results.csv`
- `output/` 中 R1-R7、T1-T4 对应回归结果 CSV
- `prompts/robustness/*.md`

未修改 `paper/main.tex`。以下 LaTeX 片段仅供研究者人工核对后复制。本文不新增文献，因此不存在未经核验的引用；如后续新增文献，必须在引用后标注 `citation needed after verification`，并在核验前不得写入具体作者、年份或结论。

## 一、总体修订判断

当前初稿已经声明数据为合成数据，但仍有以下实证写作缺口：

1. `Draft Result Summary` 仅作定性描述，没有报告主 DID 系数、聚类标准误、p 值和样本量。
2. 初稿只提到事件研究和安慰剂，没有完整报告 R1-R7、T1-T4，也没有呈现 R2 与 T3 的警示结果。
3. 初稿缺少独立的“稳健性检验”和“研究局限性”章节。
4. `A Simple Theory Channel` 中提到管理能力，但当前 T3 交互项不显著，不能把该设定写成已经得到实证验证的互补机制。
5. 需要明确区分统计稳健性、主题解释和真实世界因果证据。

## 二、逐条修订建议

### 建议 1：补充主回归结果

【原文位置】：`paper/main.tex` 的 `\section{Draft Result Summary}`，当前仅有 “digital transformation is associated with higher log productivity after adoption” 的定性表述。

【现存问题】：没有报告主回归系数、聚类标准误、p 值、样本量，也没有说明 Stata 与 Python 结果相互核对后的数值。读者无法判断估计结果的规模和统计精度。

【建议改写LaTeX片段】：

```latex
\subsection{Baseline Estimate}
Using the synthetic firm panel, the baseline two-way fixed-effects DID estimate on
$\log(TFP)$ is $\hat{\tau}=0.120920$, with a firm-clustered standard error of
$0.004725$, $p<0.001$, and $N=3{,}240$. The corresponding Stata and Python output
files report the same coefficient to the displayed precision. This estimate is a
statistical result from the simulated design and should not be interpreted as a
causal effect for real firms or policies.
```

【证据溯源】：`output/stata_did_results.csv` 报告 `estimate=0.12091953`、`std_error=0.0047233598`、`p_value=0`、`n_obs=3240`；`output/python_did_results.csv` 报告 `estimate=0.12091953763494445`、`std_error_cluster_firm=0.0047250064847687125`、`p_value=1.9017439678794813e-144`、`n_obs=3240`；`output/eval_robustness_report.md` 第 1 节交叉核对了两者。

### 建议 2：不要把平行趋势检验写成完全证明

【原文位置】：`paper/main.tex` 的 `\section{Identification Checks}` 及图 `fig:parallel-trends`。

【现存问题】：初稿只说图形用于检查，没有给出联合检验结果。不能把处理前不显著等同于平行趋势被完全证明。

【建议改写LaTeX片段】：

```latex
\subsection{Pre-treatment Trend Check}
The joint test of the three pre-treatment event-study coefficients gives
$F=0.492261$ and $p=0.687866$ with $N=3{,}240$. The individual pre-treatment
$p$-values are $0.733356$, $0.665228$, and $0.244528$. These results do not reject
zero pre-treatment coefficients in this simulated sample. They provide supportive
pre-trend evidence, but they do not prove the parallel-trends assumption or rule
out all time-varying confounding.
```

【证据溯源】：`output/R1_pretrend_joint_test.csv`；`output/R1_event_study.csv`；`prompts/robustness/R1.md`；`output/eval_robustness_report.md` 的 R1 判定及残余威胁部分。

### 建议 3：新增完整“稳健性检验”章节

【原文位置】：初稿没有独立的稳健性检验章节；建议置于 `Draft Result Summary` 之后、`Reproducibility Note` 之前。

【现存问题】：遗漏 R1-R7、T1-T4 的完整检验清单，且没有披露 R2 安慰剂检验和 T3 管理能力互补项的警示结果。不能写成“所有检验均通过”。

【建议改写LaTeX片段】：

```latex
\section{Robustness Checks}

We evaluate the baseline estimate using pre-trend, placebo, outcome, control-set,
clustering, outlier, sample, treatment-measurement, heterogeneity, mechanism, and
industry-by-year fixed-effect checks. All results below are generated from the
synthetic firm panel.

\subsection{Summary of Robustness Results}
The R1 pre-trend check is classified as \emph{pass}: the joint pre-treatment test
has $F=0.492261$ and $p=0.687866$. The R3 outcome replacement, R4 control-set,
R5 clustering-level, R6 one-percent winsorization, R7 exclusion of state-owned
enterprises, T1 continuous treatment intensity, T2 size-group estimates, and T4
industry-by-year fixed-effect checks are also classified as \emph{pass} under the
reported five-percent criterion. Their core estimates remain positive and
statistically significant in the reported specifications.

The R2 placebo check is classified as \emph{warning}, not pass. Across 500
permutations, the placebo coefficient has mean $-0.000052$ and standard deviation
$0.008009$; the real estimate is at the 100th empirical percentile and the two-sided
permutation $p$-value is $0.001996$. This result does not support an explanation
based solely on random treatment assignment, but it does not by itself establish
causal identification.

The T3 mechanism check is also classified as \emph{warning}. The coefficient on
the digital-transformation by managerial-capability interaction is $0.002528$ with
$p=0.532185$ and a 95 percent confidence interval of $[-0.005404,0.010460]$.
The positive point estimate is directionally consistent with complementarity, but
the statistical evidence is insufficient to claim that mechanism.

\subsection{Robustness Details}
Replacing the outcome with labor productivity gives a coefficient of $0.912486$
with $p<0.001$ and $N=3{,}240$; its scale is not directly comparable with the
baseline log-productivity coefficient. Removing controls gives $0.120908$, while
adding the extra controls gives $0.120822$; both remain significant at five percent.
Firm-level and industry-level clustering give the same displayed coefficient,
$0.120920$, with 360 and 4 clusters respectively. Because the industry clustering
uses only four clusters, small-cluster inference remains a limitation.

One-percent winsorization gives $0.116987$ with $p<0.001$. Excluding state-owned
enterprises gives $0.122434$ with $N=2{,}655$, compared with $N=3{,}240$ in the full
sample. The continuous treatment-intensity interaction is $0.087887$ with
$p<0.001$, and both large and small firms have positive significant estimates,
$0.120154$ and $0.122708$, respectively. These group estimates are descriptive:
no formal between-group coefficient test is reported in the available output.
Finally, adding industry-by-year fixed effects gives $0.120609$ with $p<0.001$,
compared with the baseline $0.120920$.

The detailed numerical sources are `output/R1_pretrend_joint_test.csv`,
`output/R2_placebo_summary.csv`, `output/R3_outcome_replacement_results.csv`,
`output/R4_no_controls.csv`, `output/R4_extra_controls.csv`,
`output/R5_cluster_firm_id.csv`, `output/R5_cluster_industry.csv`,
`output/R6_winsorized_results.csv`, `output/R7_excluding_soe_results.csv`,
`output/T1_continuous_did_results.csv`,
`output/T2_size_heterogeneity_results.csv`,
`output/T3_managerial_capability_interaction.csv`, and
`output/T4_industry_year_fe_results.csv`.
```

【证据溯源】：`output/eval_robustness_report.md` 第 2 节和第 3 节；`output/robustness_summary.md`；上述各项 R1-R7、T1-T4 原始 CSV；对应 `prompts/robustness/*.md` 检验说明。

### 建议 4：修正理论机制与 T3 结果之间的表述

【原文位置】：`paper/main.tex` 的 `\section{A Simple Theory Channel}`，特别是 “The script calibrates $\phi$ so that the model-implied average gain is close to the simulated DID estimate.”

【现存问题】：理论部分的 $m$ 与管理能力互补设定容易被读者理解为已经得到实证验证；但 T3 交互项虽为正，却不显著。理论设定与实证机制证据需要明确区分。

【建议改写LaTeX片段】：

```latex
The theoretical expression provides a conceptual channel through which managerial
capability could complement digital intensity. It is not a direct validation of the
mechanism. In the corresponding interaction specification, the coefficient on
$Digital_{it}\times managerial\_capability_{it}$ is $0.002528$ with $p=0.532185$.
Thus, the simulated evidence is directionally compatible with complementarity but
is insufficient to establish a statistically supported mechanism.
```

【证据溯源】：`output/T3_managerial_capability_interaction.csv`；`prompts/robustness/T3.md`；`output/eval_robustness_report.md` 的 T3 判定和主题解读。

### 建议 5：补充结论稳定性段落

【原文位置】：`paper/main.tex` 的 `Draft Result Summary` 末尾；或作为稳健性章节末尾的小节。

【现存问题】：初稿没有说明哪些设定保持方向和显著性，哪些结果只提供警示或描述性支持。

【建议改写LaTeX片段】：

```latex
\subsection{Stability of the Main Conclusion}
Across the reported outcome, control-set, winsorization, sample-exclusion,
treatment-measurement, clustering, and industry-by-year fixed-effect specifications,
the estimated digital-transformation effect remains positive and statistically
significant at the five-percent level. The placebo result and the managerial-capability
interaction require qualification: R2 is classified as a warning because the
permutation $p$-value is $0.001996$, and T3 is classified as a warning because the
interaction $p$-value is $0.532185$. Accordingly, the evidence supports statistical
stability in the simulated design, but not a claim that every identification or
mechanism threat has been eliminated.
```

【证据溯源】：`output/eval_robustness_report.md` 第 3 节；`output/robustness_summary.md`；各项 R/T 原始 CSV。

### 建议 6：新增“研究局限性”章节

【原文位置】：初稿缺少研究局限性章节；建议置于稳健性检验之后、结论段之前。

【现存问题】：未集中说明合成数据性质、残余识别威胁、四个行业聚类的小样本推断风险、T2 缺少正式组间检验，以及 T3 机制证据不足。

【建议改写LaTeX片段】：

```latex
\section{Limitations}

First, the dataset is a synthetic firm panel designed for workflow demonstration.
Its estimates cannot be treated as evidence about real firms, real policies, or
real-world causal effects.

Second, the pre-treatment joint test does not reject zero pre-treatment coefficients,
but this result cannot prove parallel trends or exclude all time-varying confounding.
The placebo exercise evaluates a random-assignment explanation only and cannot by
itself establish DID identification. The available checks also do not directly test
spillovers, supply-chain transmission, general-equilibrium effects, reverse
causality, or all firm-level concurrent policies and omitted variables.

Third, inference under industry clustering should be interpreted cautiously because
the industry-cluster specification contains only four clusters. Excluding state-owned
enterprises addresses one sample-composition concern but does not rule out other
selection, attrition, entry, exit, or extrapolation problems. The continuous treatment
measure also remains subject to measurement-error and treatment-timing concerns.

Fourth, the size-group estimates are descriptive because the available output does
not report a formal between-group coefficient test. The managerial-capability
interaction is positive but statistically insignificant, so the results do not
establish a complementarity mechanism. These limitations constrain the interpretation
of the estimated association and should be retained in the conclusion.
```

【证据溯源】：`output/eval_robustness_report.md` 第 4 节和第 5 节；`output/R5_cluster_industry.csv`（4 个行业聚类）；`output/R7_excluding_soe_results.csv`；`output/T2_size_heterogeneity_results.csv`；`output/T3_managerial_capability_interaction.csv`；对应 `prompts/robustness/R1.md`、`R2-skill.md`、`R5.md`、`R7.md`、`T2.md`、`T3.md`。

### 建议 7：补充结论段并控制因果措辞

【原文位置】：初稿目前没有 `Conclusion` 章节；建议作为全文最后实质章节，放在局限性之后。

【现存问题】：需要把统计结果、警示结果和研究边界放在同一结论中，避免“证明”“必然提高”“排除所有威胁”等过强措辞。

【建议改写LaTeX片段】：

```latex
\section{Conclusion}

In the simulated firm panel and under the reported model specifications, digital
transformation is associated with a positive and statistically significant change in
log productivity. The direction and five-percent significance level are stable across
several observed outcome, control, sample, clustering, treatment-measurement, and
fixed-effect specifications. However, the placebo and managerial-capability results
are warnings rather than uniformly supportive evidence, and the available checks do
not eliminate all threats to causal interpretation. The findings should therefore be
presented as a reproducible synthetic workflow result, not as a confirmed causal
claim about real-world digital transformation.
```

【证据溯源】：`output/stata_did_results.csv`、`output/python_did_results.csv`、`output/eval_robustness_report.md` 第 3-6 节、`output/robustness_summary.md`。

## 三、建议新增章节汇总

### 1. “稳健性检验”完整 LaTeX 片段

完整片段见“建议 3”。复制时应同时保留 R2 和 T3 的警示，不得将表格中的警示改写为通过；数值应继续与对应 CSV 核对。

### 2. “研究局限性”完整 LaTeX 片段

完整片段见“建议 6”。该片段明确覆盖合成数据、平行趋势、安慰剂、溢出、反向因果、遗漏变量、小聚类数、样本选择、测量误差、T2 正式组间检验缺失和 T3 机制证据不足。

## 四、实施顺序

1. 在 `Draft Result Summary` 中加入建议 1 的主结果段。
2. 在 `Identification Checks` 中加入建议 2 的正式联合检验报告。
3. 插入建议 3 的完整稳健性检验章节。
4. 用建议 4 修正理论机制段，避免把理论通道写成已验证机制。
5. 加入建议 5 的稳定性总结。
6. 加入建议 6 的研究局限性章节。
7. 以建议 7 作为结论，并逐句检查所有因果措辞。
8. 最终由研究者人工将片段合并到论文源文件；本 Agent 输出不修改原始 `paper/main.tex`。

## 五、最终边界声明

本研究使用合成模拟企业面板数据，不代表真实世界因果证据。本文的系数、显著性和稳健性判定仅适用于当前模拟数据、样本和模型设定；R2 安慰剂检验与 T3 管理能力互补性检验保留警示，T2 规模差异未进行正式组间系数检验。所有建议均应由研究者结合原始文件最终核对和判断；不得编造数据、虚构检验结果或未经核验的文献。未修改 `paper/main.tex`。
