# 开发记录（devlog）

## 目标
为「阅读01｜文献文档解析」制作可被 Agent 调用的 Skill：把科研 PDF 解析成逐字一致、顺序正确、结构可处理、可逐条溯源的结果。

## 设计决策

1. **四维对齐**：提得全（正文/题注/脚注/参考文献不漏）、排得对（多栏阅读顺序正确）、拆得清（章节/表格/公式结构还原）、核得回（每块带 page/region/method）。

2. **工具链落地**：P1–P7 流水线用 pdf-text-tool 提文字层、pdf-render-tool 做版面分析、ocr-tool 处理扫描件，不假设固定输出。

3. **溯源表**：`parse-map.json` 记录 document/metadata/blocks/sections/tables/formulas/figures/references/boundary，每个块带 page+region+method。

4. **机器校验**：`verify_parse.py` 做文档信息、正文块、章节、表格、公式、图表、参考文献结构检查，硬错误退出码 1。

5. **规则文件**：`layout-rules.md`（版面与阅读顺序）、`table-formula-rules.md`（表格/公式还原）。

## 自测

- 用 2 栏 3 页示意文档、3 正文块、1 章节、1 表格（2×2）、1 公式、1 图、1 参考文献构建示例。
- `verify_parse.py` 对示例跑通（见提交时的自测报告）。

## 边界与限制

- 本 Skill 负责解析流程、阅读顺序与结构还原的规则；实际提取由运行时 pdf-text-tool/pdf-render-tool/ocr-tool 执行。
- 校验脚本只做结构检查，不替代对逐字一致性的最终人工/LLM 比对。
- 脚本仅标准库，无外部依赖。
