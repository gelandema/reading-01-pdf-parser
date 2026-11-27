#!/usr/bin/env python3
"""PDF 解析结果校验脚本（仅标准库）。

对 parse-map.json 做机器校验：
  1) 文档信息（file / pages / layout / born_digital）
  2) 元数据（title）
  3) 正文块（id / page / method 合法 / text）
  4) 章节（id / title / page）
  5) 表格（id / page / cells 含 row+col+text）
  6) 公式 / 图表 / 参考文献（id / page 或 text）
  7) 边界（unreadable/uncertain/missing 可空）

硬错误退出码 1，仅警告不退出。用于「提得全 / 核得回」的机器可验证证据。

用法:
  python verify_parse.py --map parse-map.json [--out report.json]
"""

import argparse
import json
import sys
from pathlib import Path

METHODS = {"text", "ocr"}
LAYOUTS = {"single-column", "two-column", "multi-column"}
STATUSES = {"success", "partial", "unable"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    data = json.loads(Path(args.map).read_text(encoding="utf-8"))
    errors, warnings = [], []

    doc = data.get("document", {})
    for key in ("file", "pages", "layout", "born_digital"):
        if key not in doc:
            errors.append(f"document missing '{key}'")
    if doc.get("layout") and doc["layout"] not in LAYOUTS:
        errors.append(f"document invalid layout '{doc['layout']}'")

    meta = data.get("metadata", {})
    if "title" not in meta:
        errors.append("metadata missing 'title'")

    for b in data.get("blocks", []):
        bid = b.get("id", "<?>")
        for key in ("id", "page", "method", "text"):
            if key not in b:
                errors.append(f"block {bid}: missing '{key}'")
        if b.get("method") and b["method"] not in METHODS:
            errors.append(f"block {bid}: invalid method '{b['method']}'")

    for s in data.get("sections", []):
        sid = s.get("id", "<?>")
        for key in ("id", "title", "page"):
            if key not in s:
                errors.append(f"section {sid}: missing '{key}'")

    for t in data.get("tables", []):
        tid = t.get("id", "<?>")
        for key in ("id", "page", "cells"):
            if key not in t:
                errors.append(f"table {tid}: missing '{key}'")
        for row in t.get("cells", []):
            for cell in row:
                for key in ("row", "col", "text"):
                    if key not in cell:
                        errors.append(f"table {tid}: cell missing '{key}'")

    for f in data.get("formulas", []):
        for key in ("id", "page"):
            if key not in f:
                errors.append(f"formula missing '{key}'")

    for fig in data.get("figures", []):
        for key in ("id", "page"):
            if key not in fig:
                errors.append(f"figure missing '{key}'")

    for r in data.get("references", []):
        for key in ("id", "text"):
            if key not in r:
                errors.append(f"reference missing '{key}'")

    if data.get("run_status") and data["run_status"] not in STATUSES:
        errors.append(f"invalid run_status '{data['run_status']}'")

    report = {
        "pages": doc.get("pages"),
        "blocks": len(data.get("blocks", [])),
        "sections": len(data.get("sections", [])),
        "tables": len(data.get("tables", [])),
        "formulas": len(data.get("formulas", [])),
        "figures": len(data.get("figures", [])),
        "references": len(data.get("references", [])),
        "errors": len(errors),
        "warnings": len(warnings),
        "errors_detail": errors,
        "warnings_detail": warnings,
    }
    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
