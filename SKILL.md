---
name: weekly-skill
description: "把科研 PDF 解析成逐字一致、阅读顺序正确、结构可处理、可逐条溯源的 Markdown 与结构化结果：先用 pdf-text-tool 提取文字层并用 pdf-render-tool 做版面分析（页眉页脚、正文、栏、图表区），双栏多栏按原版面顺序还原不串栏不错行，章节层级与表格行列/合并单元格/多层表头还原，公式上下标与希腊字母保真并按编号对照，扫描版/无文字层 PDF 用 ocr-tool 识别并做后处理校验；每段文字、每张表格、每张图指回原文页码与区块，读不出的部分如实标注而不靠猜补齐。输出 paper.md + parse-map.json（溯源） + 含 case_id 与全部 output_contract 字段的 result.json。触发词：PDF解析、文档解析、文献解析、pdf、parse、extract、OCR、扫描件、多栏、阅读顺序、表格提取、章节识别、公式提取、图表题注、参考文献提取；当任务要求解析 PDF、提取全文/表格/公式/参考文献或校正阅读顺序时也应激活。"
---

# 文献文档解析（Scientific PDF Parsing）

把一份科研 PDF 解析成**逐字一致、顺序正确、结构可处理、可逐条溯源**的结果：Markdown 正文 + 结构化溯源表，不产出「看起来像全文」的拼接文本。

## 0. 用途与适用条件

适用：期刊论文、会议论文、预印本、学位论文的 PDF 解析（全文提取、表格/公式/参考文献抽取、扫描件 OCR）。
不适用或需降级：加密 PDF、文件损坏（按 §9 异常处置，输出 partial/unable 并说明）。

**输入**：`/input/case.json`（案例元信息，可能含 output_contract）、`/input/task.md`（任务要求：解析范围、目标格式）、待解析 PDF（路径见 task.md 或 /input）。
**输出**：最终产物写 `/app/output/`，中间产物写 `/app/work/`。
**预算**：约 64 次模型请求、900 秒、单次回复 16384 token。任何阶段超时都先落盘诚实部分成果。

## 1. 六条硬规则（任何阶段不得违反）

1. **提得全**：正文、图表题注、脚注、参考文献逐字提取，不漏行、不丢段；页眉页脚单独存放，不混进正文。
2. **排得对**：双栏/多栏/跨栏/跨页按原版面顺序输出，不串栏、不错行、不把相邻段落拼成一句。
3. **拆得清**：章节层级、表格行列与单元格归属、公式上下标与希腊字母还原成可继续处理的结构。
4. **核得回**：每段文字、每张表格、每张图、每条公式指回原文页码与区块；解析依据（文字层/OCR）写清。
5. **不猜补齐**：读不出的部分如实标注 `[无法识别]`，不靠上下文猜测补字。
6. **逐字一致**：提取文字不改写、不润色、不翻译、不增删；原文缺字/错字原样保留并加注。

## 2. 执行流水线（用平台工具）

**P0 读任务（1 次调用）**：读 `/input/case.json` 与 `/input/task.md`，记录 case_id、PDF 路径、解析范围（全文/表格/公式/参考文献）、目标格式；提取 output_contract 写入 `/app/work/contract.md`。

**P1 版面探查（1–2 次调用）**：用 pdf-text-tool 提取每页文字层，用 pdf-render-tool 渲染 1–2 页。判断：页数、是否 born-digital（有文字层）还是 scanned（无文字层需 OCR）、栏数（单栏/双栏/三栏）、页眉页脚区域。写入 `/app/work/layout.md`。

**P2 文字提取（按页）**：born-digital 用 pdf-text-tool 逐页提取；scanned/无文字层页用 ocr-tool 逐页识别。每页存 `/app/work/pages/page-XXX.txt`。

**P3 版面分析（1–3 次调用）**：用 pdf-render-tool 得到每页版面：页眉/页脚区、正文栏（列框）、图表区、公式区。按 §3 多栏规则确定阅读顺序。

**P4 阅读顺序还原**：把文字块按「栏内自上而下、左栏先于右栏、跨栏图表先于其下正文」排序，跨页续接；页眉页脚剔除到 metadata。

**P5 结构识别（分节做）**：按 §4–§7 识别标题/作者/摘要/章节层级、表格、公式、图表题注、脚注、参考文献。

**P6 溯源标注**：每个正文块、表格、公式、图表带 `page` + `region`（区块）+ `method`（text/ocr）；读不出的标 `[无法识别]`。

**P7 组装（1–2 次调用）**：生成 `paper.md`（可继续处理的 Markdown）与 `parse-map.json`（溯源表）。

**P8 校验**：运行 `python resources/verify_parse.py --map /app/output/parse-map.json --out /app/work/verify-report.json`，按报告修正后重跑直至硬错误清零；生成 `result.json`（含 output_contract 全部字段 + case_id）。

## 3. 多栏阅读顺序与文字提取（排得对）

- **栏检测**：用 pdf-render-tool 的列框判断栏数；双栏论文正文按左栏→右栏、栏内自上而下排。
- **跨栏元素**：通栏标题、跨栏图表、跨栏表格先于其后的分栏正文。
- **跨页续接**：段落跨页时续接上一页结尾，不另起新段、不重复页眉。
- **页眉页脚**：页码、期刊名、DOI、运行标题提取到 metadata，不进正文；页脚脚注保留到 footnotes。
- **禁止串句**：相邻段落不合并；一行被栏切开的半句按阅读顺序拼接。

## 4. 章节与版式结构识别（拆得清）

- **层级**：按字体大小/加粗 + 编号（1 / 1.1 / 1.1.1）识别标题层级，输出 Markdown 标题 `#/##/###`。
- **元数据**：标题、作者与单位、摘要、关键词（按原文位置，不猜）。
- **参考文献**：单列为 `## References`，逐条保留原文题录；条目跨页续接。
- **脚注**：单列为 `## Footnotes`，与正文标注对应。

## 5. 表格解析（拆得清）

- **网格重建**：识别表格行线与列线；合并单元格用 Markdown 或 HTML `colspan/rowspan` 表达，多层表头保留层级。
- **跨页续表**：同表跨页时续接同一表，注明 `(续表)`，表头重复不丢。
- **单元格归属**：每个数值归属到正确行/列，不把相邻单元格拼成一个值。
- **图片型表格**：无文字层的表格图像用 ocr-tool 识别后校验，读不出标 `[无法识别]`。

## 6. 公式与特殊字符（拆得清）

- **保真**：上下标、希腊字母、特殊符号用 Unicode 或 LaTeX 表示，不丢失；按公式编号 `(1)` `(2)` 对照。
- **编号**：公式编号单列，正文引用与编号一致。
- **图片型公式**：用 ocr-tool 或对照原文，读不出标 `[无法识别]`，不猜符号。

## 7. 扫描版与 OCR（提得全）

- **判定**：某页文字层为空/极稀疏 → scanned。
- **预处理**：低分辨率/倾斜页面先说明，再 OCR；识别后做后处理校验（常见错字、行合并、栏串扰）。
- **校验**：OCR 结果与 pdf-render-tool 渲染图抽查对照；不确定的字标 `[无法识别]` 或 `[不确定: 原文形态]`。

## 8. 输出契约（读得懂）

**paper.md**：可继续处理的 Markdown 全文（逐字一致 + 章节层级 + 表格 + 公式 + 图表题注 + 参考文献 + 脚注）。

**parse-map.json**（机器读，schema 见 `resources/parse-schema.json`）：

```json
{
  "case_id": "…",
  "document": {"file":"paper.pdf","pages":10,"layout":"two-column","born_digital":true,"ocr_pages":[]},
  "metadata": {"title":"…","authors":["…"],"affiliations":["…"],"abstract":"…","keywords":["…"],"headers_footers":{"page":"…"}},
  "blocks": [{"id":"b-01","page":1,"region":"left-column","method":"text","text":"…","type":"body"}],
  "sections": [{"id":"sec-01","level":2,"number":"1","title":"Introduction","page":1,"blocks":["b-05","b-06"]}],
  "tables": [{"id":"t-01","page":3,"caption":"…","cells":[[{"row":1,"col":1,"text":"…"}]],"method":"text","note":"合并单元格见 colspan"}],
  "formulas": [{"id":"f-01","number":"(1)","page":2,"latex":"E=mc^2","original":"…"}],
  "figures": [{"id":"fig-01","page":4,"caption":"…","region":"top-right"}],
  "references": [{"id":"ref-01","page":9,"text":"…"}],
  "boundary": {"unreadable":["page 5 right-column line 3"],"uncertain":["…"],"missing":["…"]},
  "run_status": "success"
}
```

**result.json**：含 output_contract 全部字段 + case_id + 标准封装。

## 9. 异常处置

| 情况 | 处置 |
|-|-|
| 加密 PDF / 文件损坏 | 标 unable + 原因，不强行解析 |
| 无文字层扫描件 | 走 ocr-tool，识别结果标 method=ocr |
| 图片型表格/公式 | OCR + 抽查校验，读不出标 [无法识别] |
| 乱码字体/缺字形 | 标 uncertain，保留原始字节形态说明 |
| 页码错乱/重复 | 按实际页序，页码写入 metadata，不重排正文 |
| 超预算 | 先落盘已解析页，标 partial 并列出未完成页 |

## 10. 自查清单

提交前确认：正文/题注/脚注/参考文献齐全且不混；多栏顺序正确不串栏；章节层级、表格行列、公式符号还原；每个块带 page/region/method；读不出的部分如实标注；`verify_parse.py` 硬错误为 0；result.json 覆盖 output_contract 全部字段与 case_id；示例输出已标注为示例。
