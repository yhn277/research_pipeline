#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建两个发布包。

v1：skill + 全套 py 工具（含测试），不含 MCP 服务。
v2：v1 的全部内容 + mcp/。

两个包唯一的差别是「有没有 MCP 服务层」，用于对照审核严格度。
纯文本降级包由 build.py --plain 生成，仅在 v1/v2 都被驳回时使用。

用法：python build.py
输出：dist/research-pipeline-v1.zip、dist/research-pipeline-v2.zip、dist/MANIFEST.txt
"""

import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import validate_package as vp  # noqa: E402

NAME = "research-pipeline"
DIST = os.path.join(ROOT, "dist")

DOCS = [
    "SKILL.md",
    "README.md",
    "LICENSE",
    "CHANGELOG.md",
    "references/stages.md",
    "references/gates.md",
    "references/templates.md",
    "references/antipatterns.md",
    "examples/example-perovskite-stability.md",
]

TOOLS = [
    "scripts/cli.py",
    "scripts/pipeline_core.py",
    "scripts/scaffold.py",
    "scripts/audit.py",
    "scripts/lint.py",
    "scripts/evidence.py",
    "scripts/timeline.py",
    "scripts/export_html.py",
    "scripts/validate_package.py",
    "tests/test_smoke.py",
]

MCP = [
    "mcp/server.py",
    "mcp/mcp.json.example",
    "mcp/README.md",
]

COMMON = DOCS + TOOLS
EXTRA_V2 = MCP
PLAIN = DOCS

EXCLUDE_DIRS = {"dist", "docs", "__pycache__", ".git"}


def build(tag, files):
    os.makedirs(DIST, exist_ok=True)
    path = os.path.join(DIST, "%s-%s.zip" % (NAME, tag))
    missing = []
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in files:
            src = os.path.join(ROOT, rel)
            if not os.path.isfile(src):
                missing.append(rel)
                continue
            # 平台要求 zip 第一层直接是 SKILL.md，所以不套顶层目录
            z.write(src, rel.replace(os.sep, "/"))
    size = os.path.getsize(path)
    print("%-8s %6d 个文件  %7.1f KB  %s" % (tag, len(files) - len(missing), size / 1024.0, path))
    if missing:
        print("  缺文件：%s" % ", ".join(missing))
    return path, size


def tree(path):
    with zipfile.ZipFile(path) as z:
        return sorted(i.filename for i in z.infolist())


def main():
    print("构建 %s" % NAME)
    p1, s1 = build("v1", COMMON)
    p2, s2 = build("v2", COMMON + EXTRA_V2)

    t1, t2 = tree(p1), tree(p2)
    assert set(t1) <= set(t2), "v1 的文件必须全部包含在 v2 中"
    diff = [f for f in t2 if f not in set(t1)]
    print("")
    print("对照变量（v2 独有）：")
    for f in diff:
        print("  + %s" % f)
    print("")
    print("包体差 %.1f KB，仅由 MCP 服务层造成。" % ((s2 - s1) / 1024.0))

    if "--plain" in os.sys.argv:
        p0, s0 = build("plain", PLAIN)
        print("降级包 %.1f KB（无任何可执行文件，仅在 v1/v2 被拒时使用）" % (s0 / 1024.0))

    manifest = os.path.join(DIST, "MANIFEST.txt")
    with open(manifest, "w", encoding="utf-8", newline="\n") as f:
        f.write("%s 发布包清单\n\n" % NAME)
        for tag, p, s in (("v1", p1, s1), ("v2", p2, s2)):
            f.write("[%s] %.1f KB  共 %d 个文件\n" % (tag, s / 1024.0, len(tree(p))))
            for item in tree(p):
                f.write("  %s\n" % item)
            f.write("\n")
    print("清单：%s" % manifest)

    print("")
    print("=== 上传前自检 ===")
    bad = 0
    for tag, p in (("v1", p1), ("v2", p2)):
        rep = vp.Report()
        vp.check_zip(p, rep)
        print("[%s] %s" % (tag, "通过" if not rep.failed else "%d 项未通过" % len(rep.failed)))
        for x in rep.failed:
            print("     FAIL  %s  -> %s" % (x["msg"], x["detail"]))
        bad += 1 if rep.failed else 0
    if bad:
        print("")
        print("有包未通过自检，不要上传。")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
