# 论文修订任务
## 任务目标
基于项目 output/eval_robustness_report.md综合评估报告，对paper/main.tex给出实证论文修改建议。
禁止直接修改、覆盖paper目录下任意tex原始源文件，只产出外部修订建议文档。

## 输入文件清单
1. paper/main.tex 论文初稿
2. output/eval_robustness_report.md Part‑C综合评估报告
3. output/robustness_summary.md 稳健性汇总
4. output目录下全部csv回归结果、图片

## 工作流程
1. 读取paper/main.tex，定位：基准回归章节、稳健性检验章节、结果讨论、研究局限、结论部分。
2. 对照综合评估报告，找出文稿和实证结果不一致问题：
    - 文字描述和回归系数、显著性冲突
    - 遗漏R1‑R7、T1‑T4稳健性检验说明
    - 过度夸大因果，混淆统计显著与因果效应
    - 缺少合成模拟数据集免责声明
3. 输出两份产物：
① paper/revision_suggestions.md，逐条格式：
【原文位置】：tex文件中对应章节/行号描述
【现存问题】：写清楚问题
【建议改写LaTeX片段】：给出可以直接复制粘贴的tex代码片段
【证据溯源】：写明来自output下哪一个文件
② 产出新增章节片段：“稳健性检验”完整LaTeX片段、“研究局限性”完整LaTeX片段。
4. 修订建议末尾必须加入：本研究使用合成模拟企业面板数据，不代表真实世界因果证据。

## 硬性边界
1. **绝不改写paper/main.tex原始文件**，只输出建议。
2. 如果输入文件缺失，直接写明缺失文件名，禁止编造回归结果、编造文字。
3. 新增参考文献必须标注：`citation needed after verification`，不虚构文献。
4. 所有建议必须能够溯源项目output文件夹内的结果。

输出全部写入 paper/revision_suggestions.md，不要把完整文档输出对话窗口。
