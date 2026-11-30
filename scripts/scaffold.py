#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成研究流水线的项目骨架。

用法：
    python scaffold.py --topic "研究主题" --level standard --out ./my-project

只在本机写文件，不联网。已存在的文件默认不覆盖（加 --force 才覆盖）。
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pipeline_core as core


ARTIFACT_TEMPLATES = {
    "00-probe.md": """# 命题诊断

## 候选问句

### 候选 1

在 {限定条件} 下，{B} 与 {C} 的关系是 {D}。

| 维度 | 评分 1-5 | 理由 |
|---|---|---|
| 范围可控 |  |  |
| 变量可测 |  |  |
| 可被证伪 |  |  |
| 材料可得 |  |  |

**放弃条件**：

### 候选 2

（同上）

### 候选 3

（同上）

## 结论

选定候选 {n}。理由：

## 我看到的矛盾

{文献 A 的结论} vs {文献 B 的结论}，分歧可能在 {样本 / 测量 / 时间窗}。

## 三条不涉及

1.
2.
3.
""",
    "01-scope.md": """# 范围与假设

## 概念操作化

| 概念 | 操作化定义（怎么测） | 数据来源 |
|---|---|---|
|  |  |  |

## 假设

| 编号 | 假设 | 类型 | 自变量 | 因变量 | 可观测预测 |
|---|---|---|---|---|---|
| H1 |  | 主假设 |  |  |  |
| H2 |  | 竞争假设 |  |  |  |

## 排除标准

- 纳入：
- 排除：

## 三条不涉及

1. 对象边界：
2. 时间边界：
3. 地域或情境边界：
""",
    "02-evidence.csv": """id,来源,年份,类型,结论,与假设关系,质量备注
E-01,,,,,,
""",
    "02-landscape.md": """# 证据地图

## 三个圈

**核心（读全文，10 篇）**：

**方法（学怎么做，5 篇）**：

**反面（唱反调，5 篇）**：

## 争议地图

| 争议 | 一方 | 另一方 | 分歧点 | 我的判断 |
|---|---|---|---|---|
|  |  |  |  |  |

## 缺口陈述

现有研究普遍认为 {共识}，但没有回答 {缺口}。之所以重要，是因为 {后果}。
可能的原因：{方法限制 / 数据不可得 / 概念未操作化}。
""",
    "03-design.md": """# 方法与设计

## 方法—假设对应

| 假设 | 方法 | 为什么这个方法能回答它 |
|---|---|---|
| H1 |  |  |

## 材料与样本

- 来源：
- 数量与理由：
- 纳入标准：
- 排除标准：

## 判定规则（先写死）

| 结果 | 判定 |
|---|---|
| {指标} ≥ {阈值} | 支持 H1 |
| {指标} ≤ {阈值} | 反驳 H1 |
| 介于两者之间 | 无效，处理方式： |

## 降级方案

主方案：
触发信号：
替代方案：
替代会损失：
""",
    "04-claims.md": """# 论证

## 主张 1

- **主张**：
- **证据**：见 E-（证据表行号）
- **推理**：
- **反驳**：
- **回应**：

## 图表清单

| 图号 | 一句话结论 | 数据来源 | 单位 |
|---|---|---|---|
| 图 1 |  |  |  |

## 局限

（写具体影响，不写免罪符）
""",
    "05-review.md": """# 校验记录

## 三角色走查

### 怀疑者

攻击点 1：{…} → 回应：
攻击点 2：{…} → 回应：
攻击点 3：{…} → 回应：

### 复现者

按 03-design.md 能否重复：{能 / 不能}
缺的参数：

### 外行

读完第一页能否说出研究问题：{能 / 不能}
卡住的地方：

## 引用核对

| 证据 id | 核对项 | 结果 |
|---|---|---|
| E-01 | 作者 / 年份 / 结论 |  |

## 数字一致性

| 数字 | 出现位置 | 是否一致 |
|---|---|---|
|  |  |  |

## 反模式自查

| # | 条目 | 命中 | 处理 |
|---|---|---|---|
| 1 | 选题靠热点 |  |  |
| 2 | 综述冒充研究 |  |  |
| 3 | 证据表只有支持项 |  |  |
| 4 | 转引冒充读原文 |  |  |
| 5 | 概念不操作化 |  |  |
| 6 | 方法比问题复杂 |  |  |
| 7 | 没有 null result 出路 |  |  |
| 8 | 结论强度超过证据 |  |  |
| 9 | 图表脱离正文不可读 |  |  |
| 10 | 局限写成免罪符 |  |  |
| 11 | 反证一句话打发 |  |  |
| 12 | 摘要与结论打架 |  |  |
""",
    "06-final.md": """# {题目}

## 摘要

（最后写。写完回头检查与结论是否矛盾，摘要里的每个数字能否在正文找到。）

## 一、引言

## 二、文献与研究缺口

## 三、方法与数据

## 四、结果

## 五、讨论

## 六、局限

## 七、结论

## 参考文献

（只用一种体例）
""",
}


def write_file(path, content, force=False):
    if os.path.exists(path) and not force:
        return "skip"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    return "write"


def main(argv=None):
    ap = argparse.ArgumentParser(description="生成研究流水线项目骨架")
    ap.add_argument("--topic", required=True, help="研究主题")
    ap.add_argument("--level", default="standard", choices=["quick", "standard", "deep"])
    ap.add_argument("--out", default=".", help="输出目录（默认当前目录）")
    ap.add_argument("--venue", default="未指定", help="目标载体，如 期刊 / 学位论文")
    ap.add_argument("--weeks", type=int, default=None, help="总周数")
    ap.add_argument("--force", action="store_true", help="覆盖已存在文件")
    args = ap.parse_args(argv)

    try:
        topic = core.validate_topic(args.topic)
        plan = core.build_plan(topic, args.level, args.venue, args.weeks)
    except ValueError as e:
        sys.stderr.write("参数错误：%s\n" % e)
        return 2

    root = os.path.abspath(args.out)
    os.makedirs(root, exist_ok=True)

    written, skipped = [], []
    if write_file(os.path.join(root, "pipeline.md"), plan, args.force) == "write":
        written.append("pipeline.md")
    else:
        skipped.append("pipeline.md")

    for stage, name in core.expected_artifacts(args.level):
        target = os.path.join(root, name)
        if name.endswith("/") or name in ("04-figures",):
            os.makedirs(target, exist_ok=True)
            readme = os.path.join(target, "README.md")
            if write_file(readme, "# 图表\n\n每张图一个文件；标题写成结论句，不用「图 1 变量分布」这种标签式标题。\n", args.force) == "write":
                written.append(name + "/README.md")
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        tpl = ARTIFACT_TEMPLATES.get(name, "# %s\n" % name)
        if write_file(target, tpl, args.force) == "write":
            written.append(name)
        else:
            skipped.append(name)

    print("项目骨架：%s" % root)
    print("规模：%s（证据底线 %d 条）" % (args.level, core.LEVELS[args.level]["evidence_min"]))
    print("新建 %d 个文件" % len(written))
    if skipped:
        print("跳过 %d 个已存在文件（--force 可覆盖）" % len(skipped))
    print("")
    print("下一步：")
    print("  1. 打开 pipeline.md，先把「一、命题」写成一个可证伪的关系句")
    print("  2. 过 G0 之后再动 01-scope.md")
    print("  3. 每完成一个阶段，运行 audit.py 做一次门禁体检")
    return 0


if __name__ == "__main__":
    sys.exit(main())
