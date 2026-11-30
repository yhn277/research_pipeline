#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对研究流水线项目做门禁体检。

用法：
    python audit.py --path ./my-project --level standard

退出码：0 全部就位；1 有缺失或过简（门禁未通过）；2 参数或路径错误。
只读，不修改任何文件。
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pipeline_core as core


def main(argv=None):
    ap = argparse.ArgumentParser(description="研究流水线门禁体检")
    ap.add_argument("--path", default=".", help="项目目录")
    ap.add_argument("--level", default="standard", choices=["quick", "standard", "deep"])
    ap.add_argument("--json", action="store_true", help="输出 JSON 而非表格")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        sys.stderr.write("目录不存在：%s\n" % root)
        return 2

    report = core.audit_dir(root, args.level)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(core.audit_text(root, args.level))

    return 0 if (report["missing"] == 0 and report["empty"] == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
