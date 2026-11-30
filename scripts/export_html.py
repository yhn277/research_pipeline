#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把流水线计划导成单页 HTML 看板。

单文件、无外部资源、无脚本，双击就能看，能直接打印或转 PDF。
勾选框在浏览器里可点（不保存），适合当进度板贴着看。

用法：
    python export_html.py --topic "研究主题" --level standard --out dashboard.html
    python export_html.py --topic "研究主题" --level standard --venue "期刊论文" --weeks 12
"""

import argparse
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pipeline_core as core

CSS = """
:root { --ink:#1c1c1a; --muted:#5f5e5a; --line:#dedcd4; --bg:#fbfaf7; --card:#ffffff; --accent:#185fa5; }
* { box-sizing:border-box; }
body { margin:0; padding:40px 24px; background:var(--bg); color:var(--ink);
       font-family:-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
       font-size:14px; line-height:1.7; }
.wrap { max-width:860px; margin:0 auto; }
h1 { font-size:22px; font-weight:600; margin:0 0 6px; letter-spacing:-0.2px; }
.meta { color:var(--muted); font-size:13px; margin-bottom:28px; }
.meta span { margin-right:16px; }
.grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:14px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:16px 18px; }
.card h3 { font-size:14px; font-weight:600; margin:0 0 4px; }
.card .goal { color:var(--muted); font-size:12px; margin-bottom:10px; }
.gate { display:inline-block; font-size:11px; padding:1px 7px; border:1px solid var(--accent);
        color:var(--accent); border-radius:20px; margin-bottom:10px; }
ul { margin:0; padding-left:0; list-style:none; }
li { font-size:12.5px; color:var(--muted); padding-left:20px; position:relative; margin-bottom:5px; }
li:before { content:""; position:absolute; left:0; top:6px; width:11px; height:11px;
            border:1px solid #b4b2a9; border-radius:3px; }
.art { margin-top:10px; font-family:ui-monospace,Menlo,Consolas,monospace; font-size:11.5px;
       color:var(--accent); }
h2 { font-size:15px; font-weight:600; margin:34px 0 12px; padding-bottom:6px;
     border-bottom:1px solid var(--line); }
table { width:100%; border-collapse:collapse; font-size:13px; }
th,td { text-align:left; padding:7px 10px; border-bottom:1px solid var(--line); }
th { font-weight:500; color:var(--muted); font-size:12px; }
.foot { margin-top:36px; color:var(--muted); font-size:12px; }
"""


def build_html(topic, level="standard", venue="未指定", weeks=None, start=None):
    key = core.get_level(level)
    cfg = core.LEVELS[key]
    wk = int(weeks) if weeks else cfg["weeks"]
    plan_items = core.schedule(key, wk, start)
    stages = [core.stage_by_code(c) for c in cfg["stages"]]

    e = html.escape
    out = []
    a = out.append
    a("<!DOCTYPE html>")
    a('<html lang="zh-CN"><head><meta charset="utf-8">')
    a('<meta name="viewport" content="width=device-width,initial-scale=1">')
    a("<title>%s · 研究流水线</title>" % e(topic))
    a("<style>%s</style></head><body><div class=\"wrap\">" % CSS)
    a("<h1>%s</h1>" % e(topic))
    a('<div class="meta"><span>规模 %s</span><span>载体 %s</span>'
      "<span>期限 %d 周</span><span>证据底线 %d 条</span></div>"
      % (e(key), e(venue), wk, cfg["evidence_min"]))

    a('<h2>阶段</h2><div class="grid">')
    for s in stages:
        g = core.GATES[s["gate"]]
        a('<div class="card">')
        a("<h3>%s %s</h3>" % (e(s["code"]), e(s["name"])))
        a('<div class="goal">%s</div>' % e(s["goal"]))
        a('<div class="gate">%s %s</div>' % (e(s["gate"]), e(g["name"])))
        a("<ul>")
        for act in s["actions"]:
            a("<li>%s</li>" % e(act))
        a("</ul>")
        a('<div class="art">%s</div>' % e(" · ".join(s["artifacts"])))
        a("</div>")
    a("</div>")

    a("<h2>门禁判据</h2><table><tr><th>门禁</th><th>判据</th><th>不过怎么办</th></tr>")
    for s in stages:
        g = core.GATES[s["gate"]]
        crit = "<br>".join("· " + e(c) for c in g["criteria"])
        a("<tr><td>%s %s</td><td>%s</td><td>%s</td></tr>"
          % (e(s["gate"]), e(g["name"]), crit, e(g["if_fail"])))
    a("</table>")

    a("<h2>排期</h2><table><tr><th>阶段</th><th>占比</th><th>天数</th><th>周次</th></tr>")
    for it in plan_items["items"]:
        a("<tr><td>%s %s</td><td>%s</td><td>%d</td><td>W%d–W%d</td></tr>"
          % (e(it["code"]), e(it["name"]), e(it["share"]), it["days"],
             it["start_week"], it["end_week"]))
    a("</table>")

    a("<h2>12 种自欺模式</h2><table><tr><th>#</th><th>模式</th><th>识别信号</th></tr>")
    for i, (name, sig) in enumerate(core.ANTIPATTERNS, 1):
        a("<tr><td>%d</td><td>%s</td><td>%s</td></tr>" % (i, e(name), e(sig)))
    a("</table>")

    a('<div class="foot">research-pipeline v0.1.0 · 门禁未通过不得推进下一阶段</div>')
    a("</div></body></html>")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="导出单页 HTML 看板")
    ap.add_argument("--topic", required=True)
    ap.add_argument("--level", default="standard", choices=["quick", "standard", "deep"])
    ap.add_argument("--venue", default="未指定")
    ap.add_argument("--weeks", type=int, default=None)
    ap.add_argument("--start", default=None)
    ap.add_argument("--out", default="pipeline-dashboard.html")
    args = ap.parse_args(argv)

    try:
        doc = build_html(args.topic, args.level, args.venue, args.weeks, args.start)
    except ValueError as e:
        sys.stderr.write("参数错误：%s\n" % e)
        return 2

    path = os.path.abspath(args.out)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    print("已生成 %s（%.1f KB）" % (path, os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
