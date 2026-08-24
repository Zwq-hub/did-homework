# AI Audit Log

## Template

```markdown
## YYYY-MM-DD HH:MM

- 工具：
- 任务：
- 接受的输出：
- 拒绝或修改的输出：
- 验证方式：
- 研究者判断：
```

## 2026-06-03 讲座准备

- 工具：GitHub Copilot / Claude Code
- 任务：创建合成 DID 演示项目、脚本、讲座 slides 和 handout 初稿
- 接受的输出：项目结构、Python 数据生成脚本、Python DID 分析脚本、Stata/Matlab fallback 脚本、Jupyter 研究备忘录、LaTeX 正式写作骨架
- 拒绝或修改的输出：不使用真实数据；不把模拟结果解释为真实政策结论；不把 MCP 配置作为现场必要条件
- 验证方式：运行 Python 脚本，导出 Jupyter notebook，渲染讲座 slides/handout，检查输出是否可从脚本再生成
- 研究者判断：本项目只用于演示科研工作流，不用于实证结论

## 2026-06-03 数字化转型 demo 修订

- 工具：GitHub Copilot / VS Code / Stata CLI / Matlab CLI
- 任务：将原通用 DID demo 改为“数字化转型与企业生产率”的模拟研究项目
- 接受的输出：企业面板数据生成脚本、Stata DID/事件研究/安慰剂检验脚本、Matlab 理论模型脚本、Stata kernel notebook、Matlab kernel notebook、研究备忘录 notebook、LaTeX 初稿
- 拒绝或修改的输出：不再使用泛化政策示例；不把模拟结果解释为真实企业数字化转型效果；不要求现场 MCP 必须可用
- 验证方式：通过 CLI 重跑 Python、Stata、Matlab、LaTeX、Quarto 与 notebook JSON 检查
- 研究者判断：该 demo 更贴近经济学研究学生和教师的完整工作流，但仍然只用于教学展示

## 2026-06-03 双语论文写作示范

- 工具：GitHub Copilot / VS Code / Crossref API / XeLaTeX
- 任务：将 Stata DID notebook、Matlab AI 采用模型 notebook 与 output 结果扩展为中英文经济学论文写作示范，并把对应 prompt 放入 prompt-cards.md
- 输入材料：README.md、notebooks/digital_stata_did.ipynb、notebooks/digital_matlab_model.ipynb、notebooks/research_memo.ipynb、output/stata_did_results.csv、output/stata_event_study.csv、output/stata_placebo_results.csv、output/matlab_theory_estimates.csv、output/matlab_productivity_surface.csv、output/digital_parallel_trends.png、output/stata_event_study_ci.png、output/matlab_theory_model.png、paper/main.tex
- 接受的输出：prompts/prompt-cards.md 第 9 张“双语经济学论文写作”prompt；paper/main_zh.tex；paper/main_en.tex；paper/references.bib
- 拒绝或修改的输出：不引用未能通过 Crossref/DOI 核查的旧 DOI 条目；不把合成数据结果写成真实企业数字化转型证据；不记录隐藏思维链，只记录可审计的决策摘要和验证证据
- 关键写作决策摘要：中文与英文论文分成两个 LaTeX 源文件；两篇论文都保留完整经济学论文结构；真实 output 数值进入结果段落；Matlab 模型定位为机制示范而非结构估计
- 文献核查方式：通过 Crossref API 核查 DOI 元数据。已核查并使用 Bloom, Sadun and Van Reenen (2012)；Bertrand, Duflo and Mullainathan (2004)；Callaway and Sant'Anna (2021)；Sun and Abraham (2021)；Goodman-Bacon (2021)；Acemoglu and Restrepo (2019)；Agrawal, Gans and Goldfarb (2019)。旧 DOI 10.1162/003355303322552328 未能通过 Crossref 返回元数据，未纳入 references.bib
- LaTeX 编译命令：latexmk -xelatex -outdir=paper -interaction=nonstopmode -halt-on-error paper/main_zh.tex；latexmk -xelatex -outdir=paper -interaction=nonstopmode -halt-on-error paper/main_en.tex
- 验证方式：已运行 XeLaTeX 编译命令并确认 paper/main_zh.pdf、paper/main_en.pdf 非空；检查 Markdown/LaTeX 诊断
- 研究者判断：该写作示范适合课堂展示“基于已验证结果写论文”的 AI 工作流，但论文中的实证结论仍仅适用于合成数据演示

## 2026-06-03 Stata 回归表自动化

- 工具：GitHub Copilot / VS Code / Stata CLI / XeLaTeX
- 任务：调整 digital_stata_did.ipynb 的 DID 回归分析部分，生成可被 LaTeX 直接引用的星号显著性回归表，并同步更新中英文论文
- 接受的输出：notebooks/digital_stata_did.ipynb 中新增 LaTeX 表格导出逻辑；scripts/run_stata_did.do 中同步新增 fallback 导出逻辑；output/stata_regression_table.tex；paper/main_zh.tex 与 paper/main_en.tex 中的主结果表改为 \input{} 自动引用
- 拒绝或修改的输出：不再在论文中手写单变量简表，避免论文表格与 Stata 回归结果分叉；不依赖 esttab/estout 等额外用户命令生成最终表格
- 验证方式：运行 python -m json.tool 检查 notebook JSON；运行 stata -b do scripts/run_stata_did.do 生成表格；运行 XeLaTeX 编译中英文论文并确认 PDF 非空
- 研究者判断：该表格适合课堂展示“从 Stata 回归结果到 LaTeX 论文表格”的自动化链条；数值仍仅服务于合成数据教学示范

## 2026-06-03 中文 Word 论文格式转换

- 工具：GitHub Copilot / VS Code / python-docx
- 任务：将 paper/main_zh.tex 转换为符合中文期刊排版要求的 Word 文档
- 接受的输出：scripts/convert_zh_paper_to_word.py；paper/main_zh_word.docx
- 格式处理摘要：标题居中宋体小三；作者信息使用星号脚注式说明；内容提要使用黑体小四标题与仿宋小四正文；节标题居中宋体小三；正文使用仿宋并设置首行缩进；表格变量名改为中文，采用 Panel 行、分组行、变量名行、列号行结构；表格正文使用仿宋小五，备注使用宋体六号；参考文献无编号并按英文期刊格式列出完整作者
- 拒绝或修改的输出：未直接使用 Pandoc 默认转换，因为默认样式难以满足中文字体、字号、表格表头层级和参考文献格式要求；改用 python-docx 直接控制 Word 样式
- 验证方式：运行转换脚本；确认 paper/main_zh_word.docx 非空；使用 unzip -t 检查 docx 压缩包结构；使用 python-docx 读取段落、表格和图片关系数量；检查脚本诊断无错误
- 研究者判断：该 Word 文档适合作为中文期刊格式演示版；由于 python-docx 不原生支持真实 Word 脚注，作者信息采用星号标记加脚注式说明段落呈现

## 2026-06-04 11:10 中文 Word 论文重新导出

- 工具：Codex / python-docx
- 任务：读取 latex-to-word-zh 技能说明，并将 paper/main_zh.tex 重新导出为中文 Word 文档
- 接受的输出：复用 scripts/convert_zh_paper_to_word.py 生成 paper/main_zh_word.docx
- 拒绝或修改的输出：未改动 LaTeX 源文件和转换脚本；继续使用 python-docx 而非 Pandoc，以保留中文字体、字号、表格和图片格式控制
- 验证方式：运行 python scripts/convert_zh_paper_to_word.py；运行 python -m py_compile scripts/convert_zh_paper_to_word.py；确认 paper/main_zh_word.docx 非空；运行 unzip -t paper/main_zh_word.docx；使用 python-docx 确认文档包含 48 个段落、1 个表格和 3 张图片
- 研究者判断：重新导出的 Word 文件可作为 main_zh.tex 的中文期刊格式 Word 版本；作者说明仍采用星号加脚注式段落呈现

## 2026-08-24 R2 安慰剂检验对比

# audit-log AI协作审计日志
> Part-F diff审查记录，所有AI输出经过人工复核。

## 任务信息
- 任务：R2安慰剂检验对比
- 基线版本：Part-A 裸Prompt prompts/robustness/R2.md
- Skill版本：robustness-check Skill prompts/robustness/R2-skill.md
- git commit id(裸prompt): 301955e
- git commit id(skill运行): ____

### 1. 裸Prompt版本存在的问题
> 根据R2.md真实内容填写

- 裸 Prompt 虽然列出了【目标】、【边界】、【验证】和【汇报】四项，但结果摘要只报告了模拟次数、安慰剂系数均值、标准差和置换 p 值。
- 【验证】中要求报告真实基准系数在安慰剂分布中的分位数，但结果摘要没有给出该分位数；【汇报】要求报告真实估计值位置，结果摘要也没有给出真实估计值。
- 【验证】只笼统写“输出安慰剂检验汇总 csv、直方图 png 到 output”，没有列出具体输出文件名，因此不便逐项核对产物。
- Prompt 的【目标】要求“重复模拟回归”，但文档没有记录基准回归模型、使用的统计实现或聚类推断设定。
- 边界已说明合成数据、不得解释为真实因果证据、不修改原始 csv、不编造文献和固定随机种子；但没有像 Skill 版本一样明确禁止调用 Matlab，也没有进一步说明安慰剂检验不能单独证明因果识别成立。
- 文档中出现了与检验内容无关的孤立文本“git add .”，属于步骤记录混入结果记录，降低了审计可读性。

### 2. Skill版本输出的改善
> 根据R2-skill.md真实输出填写

- Skill 版本明确说明了安慰剂设计：在个体层面随机置换处理组标签，保持处理组数量和面板结构不变，并明确使用 Python 与 `statsmodels` 复现基准 DID。
- Skill 版本补全了验证对象和具体文件名：`output/R2_placebo_coefficients.csv`、`output/R2_placebo_summary.csv` 和 `output/R2_placebo_distribution.png`，同时记录了模拟次数和随机种子。
- Skill 版本给出了真实基准系数、标准误、p 值、经验分位数、安慰剂均值、标准差和双侧置换 p 值，补足了裸 Prompt 结果摘要中未出现的真实估计值位置和完整验证信息。
- Skill 版本增加了更明确的边界：原始 `data/` 文件只读、不调用 Matlab、不编造数值或文献，并说明安慰剂检验不能自动证明因果识别成立。
- Skill 版本的“我的观察”解释了安慰剂均值接近 0、真实估计值位于分布上尾以及置换 p 值低于 0.05，并将结论限定为不支持“基准估计只是随机处理分配造成”的解释，而非直接宣称因果效应。
- Skill 版本提出了后续核查处理组选择、处理时点、基准模型规格、预趋势和组间系统差异的建议，并明确不能为了得到更大的置换 p 值而事后调整规则。

### 3. 本质差异：制度优于指令

裸 Prompt 把任务目标、边界、验证和汇报要求一次性手动写在当前对话中，能够提出基本约束，但是否记录完整模型设定、具体文件、全部统计量和解释边界依赖本次 Prompt 是否写全、运行者是否逐项执行。其结果中已经包含四要素标题和部分边界，但出现了验证信息不完整、输出文件不具体以及无关文本混入的问题。

Skill 版本把这些要求制度化为可重复的工作步骤、固定检查项和输出模板：先识别和复现基准，再执行置换，明确输出文件，保存完整统计量和观察，并限制因果表述。因而差异不只是提醒词更多，而是把每次对话手动维护的约束变成可复用的执行制度和核验标准；本次文档中呈现的完整输出、边界声明和后续检查正是这种制度内置带来的实际改善。

### 审计元信息
- 接受输出：Skill 版本的 R2 安慰剂检验记录、完整结果摘要、明确输出文件、边界说明和后续观察。
- 手动拒绝/修改输出：裸 Prompt 版本中不完整的验证记录、未列出具体文件名的输出描述，以及孤立的“git add .”文本不作为完整审计证据；commit 字段中无法由两份 R2 文档确认的内容保留为空。
- 验证方式：比对两份 md、output 下结果文件，git diff 审查。
