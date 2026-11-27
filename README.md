# 文献文档解析（Scientific PDF Parsing）

把科研 PDF 解析成**逐字一致、顺序正确、结构可处理、可逐条溯源**的 Markdown 与结构化结果：正文、章节、表格、公式、图表、参考文献逐项提取，每块指回页码与区块，读不出的部分如实标注。

## 能力

- **提得全**：正文、图表题注、脚注、参考文献逐字提取，页眉页脚单独存放不混入正文。
- **排得对**：双栏/多栏/跨栏/跨页按原版面顺序还原，不串栏不错行。
- **拆得清**：章节层级、表格行列与合并单元格、公式上下标与希腊字母结构还原。
- **核得回**：每块带 page/region/method，读不出的部分标 `[无法识别]` 不靠猜补齐。
- **扫描件**：无文字层 PDF 走 OCR 并做后处理校验。

## 文件结构

| 文件 | 说明 |
|-|-|
| `SKILL.md` | 技能本体：硬规则、P0–P9 流水线、多栏/章节/表格/公式/OCR 规则、异常处置 |
| `resources/parse-schema.json` | parse-map.json 字段字典（JSON Schema） |
| `resources/layout-rules.md` | 版面分析与阅读顺序规则 |
| `resources/table-formula-rules.md` | 表格与公式解析规则 |
| `resources/verify_parse.py` | 解析结果校验脚本（仅标准库，硬错误退出码 1） |
| `resources/example-parse.json` | 解析溯源表示例（示意输出，已标注） |
| `resources/devlog.md` | 开发记录与边界 |

## 最小调用示例

```bash
python resources/verify_parse.py \
  --map resources/example-parse.json \
  --out verify-report.json
```

校验报告含页数、正文块、章节、表格、公式、图表、参考文献数量与错误；硬错误为 0 即通过结构与溯源字段检查。

## 适用范围与限制

适用：期刊/会议/预印本/学位论文 PDF 解析（全文、表格、公式、参考文献、扫描件 OCR）。
限制：逐字一致性以原文为准，脚本只做结构检查；加密 PDF 标 unable，读不出部分标 `[无法识别]`。

> 本仓库为「阅读01｜文献文档解析」挑战提交作品。
