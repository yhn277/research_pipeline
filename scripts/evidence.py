#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""证据表质量分析。

读 02-evidence.csv，回答 G2 那一关过不过：条数够不够、反面证据有没有、
一手二手分不分得清、有没有重复灌水、字段填没填全。

用法：
    python evidence.py --csv ./my-project/02-evidence.csv --min 15
    python evidence.py --csv ... --json
"""

import argparse
import csv
import json
import os
import sys

FIELDS = ["id", "来源", "年份", "类型", "结论", "与假设关系", "质量备注"]
RELATIONS = ("支持", "反对", "无关")
TYPES = ("一手", "二手")


def load(path):
    if not os.path.isfile(path):
        raise FileNotFoundError("证据表不存在：%s" % path)
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        row = {k: (r.get(k) or "").strip() for k in FIELDS}
        if not any(row.values()):
            continue
        if row["id"] == "id":
            continue
        out.append(row)
    return out


def analyze(path, min_rows=15, min_oppose=3):
    rows = load(path)
    total = len(rows)

    rel_count = {k: 0 for k in RELATIONS}
    type_count = {k: 0 for k in TYPES}
    unknown_rel, unknown_type = [], []
    missing = {k: 0 for k in FIELDS}
    dup = []
    seen = {}

    for r in rows:
        if r["与假设关系"] in rel_count:
            rel_count[r["与假设关系"]] += 1
        else:
            unknown_rel.append(r["id"] or "(无 id)")
        if r["类型"] in type_count:
            type_count[r["类型"]] += 1
        else:
            unknown_type.append(r["id"] or "(无 id)")
        for k in FIELDS:
            if not r[k]:
                missing[k] += 1
        key = (r["来源"], r["年份"])
        if r["来源"] and key in seen:
            dup.append((seen[key], r["id"] or "(无 id)", r["来源"], r["年份"]))
        elif r["来源"]:
            seen[key] = r["id"] or "(无 id)"

    unfilled = sum(1 for k in FIELDS if missing[k] >= total and total > 0)
    checks = [
        {"item": "证据条数", "value": total, "target": min_rows,
         "pass": total >= min_rows},
        {"item": "反面证据", "value": rel_count["反对"], "target": min_oppose,
         "pass": rel_count["反对"] >= min_oppose},
        {"item": "类型标注完整", "value": len(unknown_type), "target": 0,
         "pass": not unknown_type},
        {"item": "关系标注合法", "value": len(unknown_rel), "target": 0,
         "pass": not unknown_rel},
        {"item": "来源不重复", "value": len(dup), "target": 0,
         "pass": not dup},
        {"item": "结论字段已填", "value": total - missing["结论"], "target": total,
         "pass": missing["结论"] == 0 and total > 0},
    ]
    return {
        "path": os.path.abspath(path),
        "total": total,
        "relations": rel_count,
        "types": type_count,
        "missing": missing,
        "duplicates": [{"first": a, "again": b, "来源": c, "年份": d} for a, b, c, d in dup],
        "unknown_relation": unknown_rel,
        "unknown_type": unknown_type,
        "unfilled_columns": unfilled,
        "checks": checks,
        "gate_g2": all(c["pass"] for c in checks),
    }


def report_text(path, min_rows=15, min_oppose=3):
    a = analyze(path, min_rows, min_oppose)
    lines = []
    w = lines.append
    w("证据表体检 · %s" % a["path"])
    w("")
    w("- 记录数：%d" % a["total"])
    w("- 关系分布：支持 %d / 反对 %d / 无关 %d" % (
        a["relations"]["支持"], a["relations"]["反对"], a["relations"]["无关"]))
    w("- 类型分布：一手 %d / 二手 %d" % (a["types"]["一手"], a["types"]["二手"]))
    if a["types"]["二手"] and a["total"]:
        ratio = a["types"]["二手"] / a["total"]
        if ratio > 0.12:
            w("  > 二手占比 %.0f%%，超过 12%% 建议核对是否转引" % (ratio * 100))
    w("")
    w("| 检查项 | 实际 | 要求 | 结论 |")
    w("|---|---|---|---|")
    for c in a["checks"]:
        w("| %s | %s | %s | %s |" % (
            c["item"], c["value"], c["target"], "通过" if c["pass"] else "未通过"))
    w("")

    if a["duplicates"]:
        w("重复来源：")
        for d in a["duplicates"]:
            w("  - %s 与 %s 同源（%s %s）" % (d["first"], d["again"], d["来源"], d["年份"]))
        w("")
    if a["unknown_relation"]:
        w("关系标注不是 支持/反对/无关 的：%s" % "、".join(a["unknown_relation"]))
        w("")
    if a["unknown_type"]:
        w("类型未标 一手/二手 的：%s" % "、".join(a["unknown_type"]))
        w("")
    if a["unfilled_columns"]:
        w("整列为空的字段：%d 个" % a["unfilled_columns"])
        w("")

    w("G2 证据关：%s" % ("通过" if a["gate_g2"] else "未通过"))
    if not a["gate_g2"]:
        w("补齐未通过项再跑一次。反面证据不够时先补「反面 5 篇」，不要靠加条数凑。")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="证据表质量分析")
    ap.add_argument("--csv", required=True, help="证据表路径")
    ap.add_argument("--min", type=int, default=15, help="最少条数，默认 15")
    ap.add_argument("--min-oppose", type=int, default=3, help="最少反面证据条数，默认 3")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        if args.json:
            print(json.dumps(analyze(args.csv, args.min, args.min_oppose),
                             ensure_ascii=False, indent=2))
        else:
            print(report_text(args.csv, args.min, args.min_oppose))
    except FileNotFoundError as e:
        sys.stderr.write("%s\n" % e)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
