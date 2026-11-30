#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""发布包自检：上传前把会被驳回的形式问题挡在本地。

按平台对技能包的要求逐项检查：
  - zip 第一层直接是 SKILL.md，没有多余嵌套
  - frontmatter 八个必填字段齐全，version 是三段式
  - name 只用小写字母、数字、连字符
  - 描述里没有夸大用语
  - 包内没有密钥、本机绝对路径、系统垃圾文件
  - SKILL.md 引用的文件都在包里

用法：
    python validate_package.py --zip ../dist/research-pipeline-v1.zip
    python validate_package.py --dir ..            # 直接查目录
"""

import argparse
import json
import os
import re
import sys
import zipfile

REQUIRED_FIELDS = [
    "name", "display_name", "display_name_en",
    "description", "description_zh", "description_en",
    "version", "author",
]
OPTIONAL_FIELDS = ["examples_zh", "examples_en"]

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}[a-z0-9]$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")

SECRET_PATTERNS = [
    (r"sk-[A-Za-z0-9]{20,}", "疑似 OpenAI 风格密钥"),
    (r"ghp_[A-Za-z0-9]{20,}", "疑似 GitHub token"),
    (r"AKIA[0-9A-Z]{16}", "疑似 AWS 密钥"),
    (r"(?i)api[_-]?key\s*[:=]\s*['\"]?[A-Za-z0-9]{16,}", "疑似硬编码 API Key"),
    (r"(?i)password\s*[:=]\s*['\"][^'\"]{4,}", "疑似硬编码密码"),
]
PATH_PATTERNS = [
    (r"[A-Za-z]:\\\\?Users\\\\?[^\\\\\s\"']+", "本机绝对路径"),
    (r"/Users/[A-Za-z0-9._-]+/", "macOS 家目录路径"),
    (r"/home/[A-Za-z0-9._-]+/", "Linux 家目录路径"),
]
HYPE_WORDS = ["最强", "万能", "唯一", "全球首个", "国家级", "包治", "百分百", "绝对有效"]
JUNK_NAMES = ["__MACOSX", ".DS_Store", "Thumbs.db", "desktop.ini", "__pycache__"]


class Report(object):
    def __init__(self):
        self.items = []

    def add(self, ok, msg, detail=""):
        self.items.append({"ok": ok, "msg": msg, "detail": detail})

    @property
    def failed(self):
        return [x for x in self.items if not x["ok"]]

    def text(self):
        lines = []
        for x in self.items:
            lines.append("%s  %s%s" % ("PASS" if x["ok"] else "FAIL", x["msg"],
                                       ("  -> " + x["detail"]) if x["detail"] else ""))
        lines.append("")
        if self.failed:
            lines.append("%d 项未通过。修完再上传。" % len(self.failed))
        else:
            lines.append("全部 %d 项通过。" % len(self.items))
        return "\n".join(lines)


def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, "没找到 YAML frontmatter（文件必须以 --- 开头）"
    body = m.group(1)
    data = {}
    order = []
    for line in body.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith(" ") or line.startswith("\t"):
            continue  # 列表项，忽略
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
        order.append(k.strip())
    return data, None


def check_text(name, text, rep):
    fm, err = parse_frontmatter(text)
    if err:
        rep.add(False, "%s 的 frontmatter 可解析" % name, err)
        return
    rep.add(True, "%s 的 frontmatter 可解析" % name)

    missing = [f for f in REQUIRED_FIELDS if f not in fm or not fm[f]]
    rep.add(not missing, "%s 八个必填字段齐全" % name,
            ("缺 " + "、".join(missing)) if missing else "共 %d 项" % len(REQUIRED_FIELDS))

    nm = fm.get("name", "")
    rep.add(bool(NAME_RE.match(nm)), "%s 的 name 格式合法" % name, nm or "空")

    ver = fm.get("version", "")
    rep.add(bool(SEMVER_RE.match(ver)), "%s 的 version 是三段式" % name, ver or "空")

    desc = fm.get("description", "")
    rep.add(8 <= len(desc) <= 600, "%s 的 description 长度合适" % name, "%d 字" % len(desc))

    hits = [w for w in HYPE_WORDS if w in desc]
    rep.add(not hits, "%s 的描述无夸大用语" % name, ("含 " + "、".join(hits)) if hits else "")

    refs = set(re.findall(r"`((?:references|scripts|examples|templates)/[^`\s]+)`", text))
    return refs


def check_zip(path, rep):
    if not os.path.isfile(path):
        rep.add(False, "zip 存在", path)
        return
    z = zipfile.ZipFile(path)
    names = z.namelist()

    rep.add("SKILL.md" in names, "zip 第一层直接是 SKILL.md",
            "" if "SKILL.md" in names else "实际第一层：%s" % "、".join(sorted(
                {n.split("/")[0] for n in names})[:6]))

    nested = [n for n in names if n.count("/") == 0 and n.endswith("/") and
              any(x.startswith(n) and x != n for x in names)]
    rep.add(not nested, "没有多余套一层目录", "、".join(nested) if nested else "")

    junk = [n for n in names if any(j in n for j in JUNK_NAMES)]
    rep.add(not junk, "没有系统垃圾文件", "、".join(junk[:3]) if junk else "")

    size = os.path.getsize(path)
    rep.add(size < 10 * 1024 * 1024, "包体小于 10 MB", "%.1f KB" % (size / 1024.0))
    rep.add(len(names) <= 200, "文件数不超过 200", "%d 个" % len(names))

    text = z.read("SKILL.md").decode("utf-8") if "SKILL.md" in names else ""
    refs = check_text("SKILL.md", text, rep) or set()
    present = {r for r in refs if r in names}
    missing = sorted(refs - present)
    rep.add(not missing, "SKILL.md 引用的文件都在包内", "、".join(missing) if missing else
            "%d 个引用" % len(refs))

    leaks = []
    for n in names:
        if n.endswith((".py", ".md", ".json", ".example", ".txt")):
            body = z.read(n).decode("utf-8", "replace")
            for pat, label in SECRET_PATTERNS + PATH_PATTERNS:
                if re.search(pat, body):
                    leaks.append("%s [%s]" % (n, label))
    rep.add(not leaks, "包内无密钥与本机路径", "、".join(sorted(set(leaks))[:4]) if leaks else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description="技能包上传前自检")
    ap.add_argument("--zip", action="append", default=[], help="要检查的 zip，可多次")
    ap.add_argument("--dir", default=None, help="检查目录（SKILL.md 需在该目录下）")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if not args.zip and not args.dir:
        ap.print_help()
        return 2

    reports = {}
    for zp in args.zip:
        rep = Report()
        check_zip(zp, rep)
        reports[zp] = rep

    if args.dir:
        d = os.path.abspath(args.dir)
        rep = Report()
        skill = os.path.join(d, "SKILL.md")
        if not os.path.isfile(skill):
            rep.add(False, "目录下有 SKILL.md", skill)
        else:
            rep.add(True, "目录下有 SKILL.md")
            check_text("SKILL.md", open(skill, encoding="utf-8").read(), rep)
        reports[d] = rep

    bad = 0
    if args.json:
        print(json.dumps({k: {"failed": len(r.failed), "items": r.items}
                          for k, r in reports.items()}, ensure_ascii=False, indent=2))
    else:
        for k, r in reports.items():
            print("=== %s ===" % k)
            print(r.text())
            print("")
            bad += 1 if r.failed else 0
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
