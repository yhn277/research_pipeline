#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""研究流水线统一入口。

    python cli.py plan      --topic "研究主题" --level standard
    python cli.py stages    --level quick
    python cli.py scaffold  --topic "研究主题" --out ./proj
    python cli.py audit     --path ./proj
    python cli.py lint      --path ./proj
    python cli.py evidence  --csv ./proj/02-evidence.csv --min 15
    python cli.py timeline  --level standard --weeks 12
    python cli.py dashboard --topic "研究主题" --out board.html

各子命令的参数与对应脚本一致，可用 `python cli.py <命令> -h` 查看。
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pipeline_core as core  # noqa: E402

COMMANDS = {
    "plan": "生成 pipeline.md 正文",
    "stages": "列出阶段与门禁（JSON）",
    "scaffold": "生成项目骨架",
    "audit": "检查产物是否就位",
    "lint": "检查产物文本是否过门禁",
    "evidence": "分析证据表质量",
    "timeline": "生成排期表",
    "dashboard": "导出单页 HTML 看板",
}


def _usage():
    print("研究流水线 · 研究计划编排工具")
    print("")
    print("用法：python cli.py <命令> [参数]")
    print("")
    print("命令：")
    for k, v in COMMANDS.items():
        print("  %-10s %s" % (k, v))
    print("")
    print("例：python cli.py scaffold --topic \"钙钛矿稳定性\" --level standard --out ./proj")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        return _usage()

    cmd, rest = argv[0], argv[1:]

    if cmd == "plan":
        topic = None
        level, venue, weeks = "standard", "未指定", None
        i = 0
        while i < len(rest):
            a = rest[i]
            if a in ("--topic", "-t") and i + 1 < len(rest):
                topic = rest[i + 1]; i += 2
            elif a == "--level" and i + 1 < len(rest):
                level = rest[i + 1]; i += 2
            elif a == "--venue" and i + 1 < len(rest):
                venue = rest[i + 1]; i += 2
            elif a == "--weeks" and i + 1 < len(rest):
                weeks = int(rest[i + 1]); i += 2
            else:
                sys.stderr.write("未知参数：%s\n" % a)
                return 2
        if not topic:
            sys.stderr.write("缺少 --topic\n")
            return 2
        try:
            print(core.build_plan(topic, level, venue, weeks))
        except ValueError as e:
            sys.stderr.write("参数错误：%s\n" % e)
            return 2
        return 0

    if cmd == "stages":
        import json
        level = rest[1] if len(rest) > 1 and rest[0] == "--level" else "standard"
        try:
            print(json.dumps(core.stages_json(level), ensure_ascii=False, indent=2))
        except ValueError as e:
            sys.stderr.write("参数错误：%s\n" % e)
            return 2
        return 0

    mods = {
        "scaffold": "scaffold",
        "audit": "audit",
        "lint": "lint",
        "evidence": "evidence",
        "timeline": "timeline",
        "dashboard": "export_html",
    }
    if cmd in mods:
        mod = __import__(mods[cmd])
        return mod.main(rest)

    sys.stderr.write("未知命令：%s\n\n" % cmd)
    _usage()
    return 2


if __name__ == "__main__":
    sys.exit(main())
