#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建两个发布包。

v1：纯 skill，不含任何可执行代码。
v2：v1 的全部内容 + scripts/ + mcp/。

两个包除「是否含可执行代码」外完全一致，用于对照审核严格度。

用法：python build.py
输出：dist/research-pipeline-v1.zip、dist/research-pipeline-v2.zip、dist/MANIFEST.txt
"""

import os
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
NAME = "research-pipeline"
DIST = os.path.join(ROOT, "dist")

COMMON = [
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

EXTRA_V2 = [
    "scripts/pipeline_core.py",
    "scripts/scaffold.py",
    "scripts/audit.py",
    "mcp/server.py",
    "mcp/mcp.json.example",
    "mcp/README.md",
]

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
            z.write(src, "%s/%s" % (NAME, rel.replace(os.sep, "/")))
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
    assert t2[:len(t1)] == t1 or set(t1) <= set(t2), "v1 的文件必须全部包含在 v2 中"
    diff = [f for f in t2 if f not in set(t1)]
    print("")
    print("差异（v2 独有）：")
    for f in diff:
        print("  + %s" % f)
    print("")
    print("包体差 %.1f KB，仅由 %d 个可执行文件造成。" % ((s2 - s1) / 1024.0, len(diff)))

    manifest = os.path.join(DIST, "MANIFEST.txt")
    with open(manifest, "w", encoding="utf-8", newline="\n") as f:
        f.write("%s 发布包清单\n\n" % NAME)
        for tag, p, s in (("v1", p1, s1), ("v2", p2, s2)):
            f.write("[%s] %.1f KB\n" % (tag, s / 1024.0))
            for item in (t1 if tag == "v1" else t2):
                f.write("  %s\n" % item)
            f.write("\n")
    print("清单：%s" % manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
