#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""产物文本体检（lint）。

对研究项目的 Markdown / CSV 产物做结构性检查，回答一个问题：
"这份东西现在的样子，够不够过对应阶段的门禁？"

检查的都是可判定的东西：缺了哪个必填小节、有没有禁用词、图表编号是否连续、
结论有没有标证据行号、有没有留下占位符。

用法：
    python lint.py --path ./my-project
    python lint.py --path ./my-project --json
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pipeline_core as core

BANNED_WORDS = ["显然", "众所周知", "不言而喻", "毋庸置疑", "毫无疑问", "大家都知道"]
PLACEHOLDERS = ["TODO", "FIXME", "XXX", "待补", "待定", "【】", "{…}", "___"]

REQUIRED_SECTIONS = {
    "00-probe.md": [("放弃条件", "G0", "没有放弃条件，说明命题不可证伪")],
    "01-scope.md": [("操作化", "G1", "概念未操作化，变量无法测"),
                    ("排除", "G1", "没有排除标准，范围失控")],
    "02-landscape.md": [("缺口", "G2", "没有缺口陈述，说不清为什么值得做")],
    "03-design.md": [("判定", "G3", "没有判定规则，结果好坏无法界定"),
                     ("降级", "G3", "没有降级方案，主方案失败即卡死")],
    "04-claims.md": [("局限", "G4", "没有独立的局限一节")],
    "05-review.md": [("怀疑者", "G5", "缺怀疑者视角"),
                     ("复现者", "G5", "缺复现者视角"),
                     ("外行", "G5", "缺外行视角")],
    "06-final.md": [("摘要", "G6", "没有摘要")],
}


def _read(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def lint_file(path, name):
    """返回 (findings, stats)。findings 每项：level/rule/line/message。"""
    findings = []
    text = _read(path)
    lines = text.splitlines()

    for i, ln in enumerate(lines, 1):
        for w in BANNED_WORDS:
            if w in ln:
                findings.append({
                    "level": "error", "rule": "banned-word", "line": i,
                    "message": "禁用表述「%s」：换成可核查的说法" % w,
                })
        for p in PLACEHOLDERS:
            if p in ln:
                findings.append({
                    "level": "warn", "rule": "placeholder", "line": i,
                    "message": "残留占位符「%s」" % p,
                })

    for keyword, gate, msg in REQUIRED_SECTIONS.get(name, []):
        if keyword not in text:
            findings.append({
                "level": "error", "rule": "missing-section", "line": 0,
                "message": "%s 缺「%s」：%s" % (gate, keyword, msg),
            })

    if name == "04-claims.md" and not re.search(r"\bE-\d+", text):
        findings.append({
            "level": "error", "rule": "no-evidence-ref", "line": 0,
            "message": "G4 结论没有标证据表行号（形如 E-01）",
        })

    fig_nums = sorted({int(n) for n in re.findall(r"图\s*(\d+)", text)})
    if fig_nums:
        missing = [n for n in range(1, max(fig_nums) + 1) if n not in fig_nums]
        if missing:
            findings.append({
                "level": "error", "rule": "figure-gap", "line": 0,
                "message": "图表编号不连续，缺 图%s" % "、".join(str(m) for m in missing),
            })

    stats = {
        "chars": len(text),
        "lines": len(lines),
        "headings": len(re.findall(r"^#{1,6}\s", text, re.M)),
    }
    return findings, stats


def lint_dir(path):
    root = os.path.abspath(path)
    report = {"root": root, "files": [], "errors": 0, "warns": 0, "exists": os.path.isdir(root)}
    if not report["exists"]:
        report["summary"] = "目录不存在：%s" % root
        return report

    for f in sorted(os.listdir(root)):
        full = os.path.join(root, f)
        if not os.path.isfile(full) or not f.endswith(".md"):
            continue
        findings, stats = lint_file(full, f)
        errs = sum(1 for x in findings if x["level"] == "error")
        wn = len(findings) - errs
        report["files"].append({"file": f, "findings": findings, "stats": stats,
                                "errors": errs, "warns": wn})
        report["errors"] += errs
        report["warns"] += wn

    if not report["files"]:
        report["summary"] = "目录里没有 Markdown 产物，先跑 scaffold 生成骨架。"
    elif report["errors"]:
        report["summary"] = "发现 %d 处门禁级问题、%d 处提醒。先修 error，再谈推进。" % (
            report["errors"], report["warns"])
    else:
        report["summary"] = "无门禁级问题，%d 处提醒。" % report["warns"]
    return report


def lint_text(path):
    r = lint_dir(path)
    lines = []
    w = lines.append
    w("产物体检 · %s" % r["root"])
    w("")
    if not r["exists"]:
        w("目录不存在。")
        return "\n".join(lines)
    if not r["files"]:
        w(r["summary"])
        return "\n".join(lines)

    for f in r["files"]:
        flag = "OK" if f["errors"] == 0 else "有问题"
        w("### %s  [%s]  %d 行 / %d 字" % (f["file"], flag, f["stats"]["lines"], f["stats"]["chars"]))
        if not f["findings"]:
            w("")
            w("无问题。")
        else:
            w("")
            w("| 级别 | 规则 | 位置 | 说明 |")
            w("|---|---|---|---|")
            for x in f["findings"]:
                pos = ("第 %d 行" % x["line"]) if x["line"] else "整篇"
                w("| %s | %s | %s | %s |" % (
                    "错误" if x["level"] == "error" else "提醒", x["rule"], pos, x["message"]))
        w("")
    w(r["summary"])
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="研究产物文本体检")
    ap.add_argument("--path", default=".", help="项目目录")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        sys.stderr.write("目录不存在：%s\n" % root)
        return 2

    if args.json:
        print(json.dumps(lint_dir(root), ensure_ascii=False, indent=2))
    else:
        print(lint_text(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
