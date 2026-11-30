#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""排期生成。

按各阶段的工作量占比把总周数切成天，输出可直接贴进 pipeline.md 的排期表。

用法：
    python timeline.py --level standard --weeks 12
    python timeline.py --level deep --weeks 24 --start 2026-12-01
    python timeline.py --level quick --weeks 4 --out pipeline-schedule.md
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pipeline_core as core


def main(argv=None):
    ap = argparse.ArgumentParser(description="生成研究流水线排期")
    ap.add_argument("--level", default="standard", choices=["quick", "standard", "deep"])
    ap.add_argument("--weeks", type=int, default=None, help="总周数，不填按规模默认")
    ap.add_argument("--start", default=None, help="起始日期 YYYY-MM-DD，可选")
    ap.add_argument("--out", default=None, help="写入文件；不填则打印")
    args = ap.parse_args(argv)

    try:
        text = core.schedule_text(args.level, args.weeks, args.start)
    except ValueError as e:
        sys.stderr.write("参数错误：%s\n" % e)
        return 2

    if args.out:
        path = os.path.abspath(args.out)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")
        print("已写入 %s" % path)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
