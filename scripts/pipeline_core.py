#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""research-pipeline 共享数据与逻辑层。

仅使用 Python 标准库，不发起任何网络请求、不修改项目目录以外的任何文件。
被 scaffold.py / audit.py / mcp/server.py 共同导入。
"""

import os
import sys

MIN_MD_BYTES = 200
MIN_CSV_ROWS = 8

STAGES = [
    {
        "code": "S0",
        "name": "命题诊断",
        "en": "Probe",
        "goal": "把方向压成一个可回答、可证伪的问题",
        "actions": [
            "写 3 个候选问句：在 A 条件下，B 与 C 的关系是 D",
            "逐项打分：范围可控 / 变量可测 / 可被证伪 / 材料可得",
            "写下放弃条件：观察到什么就放弃这个题目",
            "写三条本研究不涉及（对象、时间、地域）",
        ],
        "artifacts": ["00-probe.md"],
        "gate": "G0",
        "share": "5%",
    },
    {
        "code": "S1",
        "name": "范围与假设",
        "en": "Scope",
        "goal": "立起可检验的假设，明确排除项",
        "actions": [
            "把主假设拆成自变量 / 因变量 / 中介 / 调节 / 控制",
            "给每个概念写操作化定义（怎么测）",
            "写 1-2 个竞争假设",
            "给主假设配一个可观测预测（含指标与方向）",
        ],
        "artifacts": ["01-scope.md"],
        "gate": "G1",
        "share": "10%",
    },
    {
        "code": "S2",
        "name": "证据地图",
        "en": "Evidence",
        "goal": "知道领域已有什么、缺什么、争议在哪",
        "actions": [
            "三圈检索：核心 10 篇全文 / 方法 5 篇 / 反面 5 篇",
            "建证据表：id、来源、年份、类型、结论、与假设关系、质量备注",
            "画争议地图：把结论相反的文献两两配对，写清分歧点",
            "写缺口陈述：现有研究没回答什么，为什么值得回答",
        ],
        "artifacts": ["02-evidence.csv", "02-landscape.md"],
        "gate": "G2",
        "share": "30%",
    },
    {
        "code": "S3",
        "name": "方法与设计",
        "en": "Design",
        "goal": "让假设真的能被检验",
        "actions": [
            "写清方法与假设的对应关系",
            "定材料：样本量、数据源、实验条件，给选取理由与排除标准",
            "预先写下判定规则：支持 / 反驳 / 无效 各自的阈值",
            "写降级方案，并说明降级会损失什么",
        ],
        "artifacts": ["03-design.md"],
        "gate": "G3",
        "share": "15%",
    },
    {
        "code": "S4",
        "name": "产出与论证",
        "en": "Produce",
        "goal": "把证据变成站得住的论证链",
        "actions": [
            "每小节按 主张-证据-推理-反驳-回应 组织",
            "图表先行：先定每张图要证明什么",
            "每个结论标注证据表行号（见 E-07）",
            "单独写一节本文的局限",
        ],
        "artifacts": ["04-claims.md", "04-figures"],
        "gate": "G4",
        "share": "25%",
    },
    {
        "code": "S5",
        "name": "校验与反证",
        "en": "Verify",
        "goal": "自己当最狠的审稿人",
        "actions": [
            "三角色走查：怀疑者 / 复现者 / 外行",
            "逐条核对引用：作者、年份、结论与原文一致",
            "数字一致性：正文、表格、图、摘要同数同值",
            "过一遍 12 条自欺模式",
        ],
        "artifacts": ["05-review.md"],
        "gate": "G5",
        "share": "10%",
    },
    {
        "code": "S6",
        "name": "成文与交付",
        "en": "Deliver",
        "goal": "符合目标载体规范，能直接交出去",
        "actions": [
            "按载体体例成文",
            "自检标题层级、图表编号、参考文献体例",
            "摘要最后写，回查与结论是否矛盾",
            "全文检索占位符：TODO / XXX / 待补",
        ],
        "artifacts": ["06-final.md"],
        "gate": "G6",
        "share": "5%",
    },
]

GATES = {
    "G0": {
        "name": "命题关",
        "criteria": [
            "能写成一句话的关系句，无逗号嵌套",
            "能说出一个可观测的放弃条件",
            "题目不含 研究/探讨/浅析/初探 等零信息词",
            "能指出两篇结论相反的文献（有矛盾，而非热点）",
        ],
        "if_fail": "加限定条件收窄范围；连收三次仍不成立，先做 quick 级预调研。",
    },
    "G1": {
        "name": "范围关",
        "criteria": [
            "三条本研究不涉及，覆盖对象/时间/地域",
            "主假设的每个变量都有操作化定义",
            "至少一个竞争假设，并写明它将带来的不同观察",
            "有一个含指标与方向的可观测预测",
        ],
        "if_fail": "概念定义不下来就先删掉它，通常说明它不是核心变量。",
    },
    "G2": {
        "name": "证据关",
        "criteria": [
            "证据表条数达标（quick 8 / standard 15 / deep 30）",
            "每个核心论断 ≥2 条独立来源（同课题组算 1 条）",
            "一手/二手标注 100% 覆盖",
            "反对性证据 ≥3 条",
            "能说出 ≥2 组互相矛盾的结论及分歧点",
            "有一段可读的缺口陈述",
        ],
        "if_fail": "先补反面 5 篇。反面文献找不到，说明题目可能已被证伪，回 G0。",
    },
    "G3": {
        "name": "设计关",
        "criteria": [
            "方法与假设逐条对应",
            "有判定规则：支持 / 反驳 / 无效 三种阈值",
            "有降级方案并说明损失",
            "样本或材料选取有理由、有排除标准",
            "涉及人或个人信息时已确认合规",
        ],
        "if_fail": "判定规则写不出，通常是假设太模糊，回 G1 重写。",
    },
    "G4": {
        "name": "论证关",
        "criteria": [
            "每个结论标了证据表行号",
            "全文无 显然/众所周知/不言而喻",
            "每张图有标题、单位、来源，可独立读懂",
            "有独立局限一节，写具体影响而非免罪符",
            "未把相关表述为因果（除非设计支持）",
        ],
        "if_fail": "指不回证据的结论，补证据或降级表述（提示、与……一致）。",
    },
    "G5": {
        "name": "校验关",
        "criteria": [
            "三角色走查各有书面结论",
            "反证或竞争解释被正面处理 ≥3 条",
            "引用逐条核对完毕",
            "同一数字在正文/表格/图/摘要完全一致",
            "12 条自欺模式过完",
        ],
        "if_fail": "引用不一致的删掉或换读过的。宁可少引，不可错引。",
    },
    "G6": {
        "name": "交付关",
        "criteria": [
            "标题层级连续不跳级",
            "图表编号连续且与正文引用一致",
            "参考文献只用一种体例",
            "摘要与结论不矛盾，摘要数字可在正文找到",
            "无 TODO / XXX / 待补 等占位符",
        ],
        "if_fail": "全文检索占位符；图表编号最后统一重排一次。",
    },
}

LEVELS = {
    "quick": {
        "label": "quick（课程作业 / 内部调研）",
        "stages": ["S0", "S1", "S4", "S6"],
        "evidence_min": 8,
        "deliverable": "5–10 页",
        "weeks": 4,
    },
    "standard": {
        "label": "standard（期刊投稿 / 学位论文 / 结题）",
        "stages": ["S0", "S1", "S2", "S3", "S4", "S5", "S6"],
        "evidence_min": 15,
        "deliverable": "正式稿件",
        "weeks": 12,
    },
    "deep": {
        "label": "deep（基金申请 / 多子问题大课题）",
        "stages": ["S0", "S1", "S2", "S3", "S4", "S5", "S6"],
        "evidence_min": 30,
        "deliverable": "主稿 + 附件",
        "weeks": 24,
    },
}

ANTIPATTERNS = [
    ("选题靠热点", "说不出看到的矛盾，理由是今年很火"),
    ("综述冒充研究", "题目是 XX 研究进展，没有自变量因变量"),
    ("证据表只有支持项", "与假设关系一列全是支持"),
    ("转引冒充读原文", "没读过原文却引用了它"),
    ("概念不操作化", "稳定性/韧性/高质量直接用，全文没说怎么测"),
    ("方法比问题复杂", "描述统计够了却上多层模型"),
    ("没有 null result 出路", "全文没有一句结果不显著怎么办"),
    ("结论强度超过证据", "相关说成因果，个案说成普遍"),
    ("图表脱离正文不可读", "图没有标题没有单位"),
    ("局限写成免罪符", "样本量有限未来可扩大"),
    ("反证一句话打发", "虽有学者认为 X 但本文认为 Y，无理由"),
    ("摘要与结论打架", "摘要先写完，结论改了没回头改摘要"),
]


def get_level(level):
    key = (level or "standard").strip().lower()
    if key not in LEVELS:
        raise ValueError("未知规模：%s（可选 quick / standard / deep）" % level)
    return key


def validate_topic(topic):
    t = (topic or "").strip()
    if len(t) < 4:
        raise ValueError("题目太短，至少给一个可辨识的研究方向（≥4 字）")
    if len(t) > 200:
        raise ValueError("题目过长（>200 字），请先收窄到一个方向")
    return t


def stage_by_code(code):
    for s in STAGES:
        if s["code"] == code:
            return s
    return None


def levels_of(code):
    """某个阶段参与哪些规模。"""
    return [k for k, v in LEVELS.items() if code in v["stages"]]


def build_plan(topic, level="standard", venue="未指定", weeks=None):
    """生成 pipeline.md 正文（Markdown）。"""
    key = get_level(level)
    cfg = LEVELS[key]
    topic = validate_topic(topic)
    wk = int(weeks) if weeks else cfg["weeks"]
    stages = [stage_by_code(c) for c in cfg["stages"]]

    lines = []
    w = lines.append
    w("# 研究流水线：%s" % topic)
    w("")
    w("- 规模：%s" % key)
    w("- 目标载体：%s" % venue)
    w("- 期限：W1–W%d" % wk)
    w("- 证据底线：%d 条" % cfg["evidence_min"])
    w("- 参与阶段：%s" % " → ".join(s["code"] for s in stages))
    w("")
    w("## 一、命题")
    w("")
    w("**一句话**：在 {限定条件} 下，{B} 与 {C} 的关系是 {D}。")
    w("")
    w("**放弃条件**：若观察到 {可观测现象}，则放弃该命题。")
    w("")
    w("**本研究不涉及**：")
    w("")
    w("1. {对象边界}")
    w("2. {时间边界}")
    w("3. {地域或情境边界}")
    w("")
    w("> 此节需先过 G0。写不出关系句时，不要继续生成后面的计划。")
    w("")
    w("## 二、假设")
    w("")
    w("| 编号 | 假设 | 类型 | 操作化定义 | 可观测预测 |")
    w("|---|---|---|---|---|")
    w("| H1 |  | 主假设 |  |  |")
    w("| H2 |  | 竞争假设 |  |  |")
    w("")
    w("## 三、阶段计划")
    w("")
    w("| 阶段 | 目标 | 动作 | 产出文件 | 门禁 |")
    w("|---|---|---|---|---|")
    for s in stages:
        acts = "；".join(s["actions"][:3]) + ("…" if len(s["actions"]) > 3 else "")
        w("| %s %s | %s | %s | %s | %s |" % (
            s["code"], s["name"], s["goal"], acts,
            "、".join("`%s`" % a for a in s["artifacts"]),
            "%s %s" % (s["gate"], GATES[s["gate"]]["name"]),
        ))
    w("")
    w("## 四、门禁清单")
    w("")
    for s in stages:
        g = GATES[s["gate"]]
        w("### %s %s（%s）" % (s["gate"], g["name"], s["code"]))
        w("")
        for c in g["criteria"]:
            w("- [ ] %s" % c)
        w("")
        w("> 不过怎么办：%s" % g["if_fail"])
        w("")
    w("## 五、能力调用建议")
    w("")
    w("按能力类型提出，不绑定具体工具：")
    w("")
    w("| 阶段 | 需要的能力 | 具体用法 |")
    w("|---|---|---|")
    caps = {
        "S0": ("判断", "先把题目压成关系句，再谈价值"),
        "S1": ("概念操作化", "每个核心概念一个指标 + 一个数据来源"),
        "S2": ("文献检索", "三圈检索：核心 10 / 方法 5 / 反面 5"),
        "S3": ("研究设计", "判定规则先写死，再谈执行"),
        "S4": ("数据分析、绘图", "每图一结论，图能独立读懂"),
        "S5": ("审稿", "三角色走查：怀疑者 / 复现者 / 外行"),
        "S6": ("长文写作、排版", "按载体体例自检，摘要最后写"),
    }
    for s in stages:
        cap = caps.get(s["code"], ("—", "—"))
        w("| %s %s | %s | %s |" % (s["code"], s["name"], cap[0], cap[1]))
    w("")
    w("## 六、风险与退路")
    w("")
    w("| 风险 | 触发信号 | 现在就能做的对冲 |")
    w("|---|---|---|")
    w("| 证据不足，凑不满 %d 条 | S2 进行到一半仍 < %d 条 | 先扩反面圈，再考虑收窄题目 |" % (
        cfg["evidence_min"], max(3, cfg["evidence_min"] // 2)))
    w("| 核心概念测不出来 | S1 写不出操作化定义 | 降级为代理指标，并在局限中说明偏差方向 |")
    w("| 时间被数据获取拖住 | 第一周结束仍无数据源 | 启用降级方案，先出可交付的最小版本 |")
    w("")
    w("## 七、门禁记录")
    w("")
    w("| 门禁 | 状态 | 通过日期 | 备注 |")
    w("|---|---|---|---|")
    for s in stages:
        w("| %s %s | 未开始 | — | |" % (s["gate"], GATES[s["gate"]]["name"]))
    w("")
    w("## 八、进度看板")
    w("")
    for s in stages:
        w("- [ ] %s %s" % (s["code"], s["name"]))
    w("")
    w("---")
    w("")
    w("生成器：research-pipeline v1.0.0 · 门禁未通过不得推进下一阶段")
    w("")
    return "\n".join(lines)


def expected_artifacts(level="standard"):
    """返回 [(阶段码, 产物名)] ，按阶段顺序。"""
    key = get_level(level)
    out = []
    for code in LEVELS[key]["stages"]:
        s = stage_by_code(code)
        for a in s["artifacts"]:
            out.append((code, a))
    return out


def audit_dir(path, level="standard"):
    """检查项目目录中各产物是否就位。返回 dict。"""
    key = get_level(level)
    cfg = LEVELS[key]
    root = os.path.abspath(path)
    report = {"root": root, "level": key, "exists": os.path.isdir(root), "items": []}

    if not report["exists"]:
        report["summary"] = "目录不存在：%s" % root
        return report

    missing = 0
    empty = 0
    for code, name in expected_artifacts(key):
        full = os.path.join(root, name)
        item = {"stage": code, "artifact": name, "status": "", "detail": ""}
        if not os.path.exists(full):
            item["status"] = "缺失"
            item["detail"] = "尚未创建"
            missing += 1
        elif os.path.isdir(full):
            files = [f for f in os.listdir(full)
                     if os.path.isfile(os.path.join(full, f))]
            if files:
                item["status"] = "就位"
                item["detail"] = "%d 个文件" % len(files)
            else:
                item["status"] = "空目录"
                item["detail"] = "无文件"
                empty += 1
        else:
            size = os.path.getsize(full)
            if name.endswith(".csv"):
                rows = _csv_rows(full)
                if rows < MIN_CSV_ROWS:
                    item["status"] = "不足"
                    item["detail"] = "%d 行（底线 %d）" % (rows, MIN_CSV_ROWS)
                    empty += 1
                else:
                    item["status"] = "就位"
                    item["detail"] = "%d 条记录" % rows
            elif size < MIN_MD_BYTES:
                item["status"] = "过简"
                item["detail"] = "%d 字节（底线 %d）" % (size, MIN_MD_BYTES)
                empty += 1
            else:
                item["status"] = "就位"
                item["detail"] = "%d 字节" % size
        report["items"].append(item)

    report["missing"] = missing
    report["empty"] = empty
    total = len(report["items"])
    ready = total - missing - empty
    report["ready"] = ready
    report["total"] = total
    if missing == 0 and empty == 0:
        report["summary"] = "全部 %d 项产物就位，可进入下一阶段校验。" % total
    else:
        report["summary"] = "产物 %d/%d 就位，缺失 %d 项、不足 %d 项。" % (
            ready, total, missing, empty)
    return report


def audit_text(path, level="standard"):
    r = audit_dir(path, level)
    lines = []
    w = lines.append
    w("研究流水线体检 · %s" % r["level"])
    w("目录：%s" % r["root"])
    w("")
    if not r["exists"]:
        w("目录不存在。先运行 scaffold 生成骨架。")
        return "\n".join(lines)
    w("| 阶段 | 产物 | 状态 | 说明 |")
    w("|---|---|---|---|")
    for it in r["items"]:
        w("| %s | `%s` | %s | %s |" % (it["stage"], it["artifact"], it["status"], it["detail"]))
    w("")
    w(r["summary"])
    if r["missing"] or r["empty"]:
        w("")
        w("门禁未通过，不得推进到下一阶段。按上表补齐缺失项后再跑一次。")
    return "\n".join(lines)


def _csv_rows(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            rows = [ln for ln in f.read().splitlines() if ln.strip()]
        return max(0, len(rows) - 1)
    except OSError:
        return 0


def schedule(level="standard", weeks=None, start=None):
    """按各阶段工作量占比把总周数分配成天，返回排期列表。

    用最大余额法保证各阶段天数之和恰好等于总天数，且每阶段至少 1 天。
    """
    key = get_level(level)
    total_weeks = int(weeks) if weeks else LEVELS[key]["weeks"]
    if total_weeks < 1:
        raise ValueError("周数至少为 1")
    stages = [stage_by_code(c) for c in LEVELS[key]["stages"]]
    total_days = total_weeks * 7

    shares = [float(s["share"].rstrip("%")) for s in stages]
    weight_sum = sum(shares) or 1.0
    exact = [total_days * s / weight_sum for s in shares]

    days = [max(1, int(x)) for x in exact]
    diff = total_days - sum(days)
    remainders = sorted(
        range(len(days)), key=lambda i: (exact[i] - int(exact[i])), reverse=True
    )
    idx = 0
    while diff != 0 and remainders:
        i = remainders[idx % len(remainders)]
        if diff > 0:
            days[i] += 1
            diff -= 1
        elif days[i] > 1:
            days[i] -= 1
            diff += 1
        idx += 1
        if idx > 1000:
            break

    start_date = None
    if start:
        try:
            y, m, d = [int(x) for x in str(start).replace("/", "-").split("-")]
            import datetime
            start_date = datetime.date(y, m, d)
        except (ValueError, TypeError):
            raise ValueError("start 需要 YYYY-MM-DD 格式")

    out = []
    cursor = 0
    for s, dd in zip(stages, days):
        item = {
            "code": s["code"],
            "name": s["name"],
            "share": s["share"],
            "days": dd,
            "start_week": cursor // 7 + 1,
            "end_week": (cursor + dd - 1) // 7 + 1,
            "gate": s["gate"],
        }
        if start_date:
            import datetime
            item["start_date"] = (start_date + datetime.timedelta(days=cursor)).isoformat()
            item["end_date"] = (start_date + datetime.timedelta(days=cursor + dd - 1)).isoformat()
        cursor += dd
        out.append(item)
    return {"level": key, "weeks": total_weeks, "days": total_days,
            "start": start_date.isoformat() if start_date else None, "items": out}


def schedule_text(level="standard", weeks=None, start=None):
    sc = schedule(level, weeks, start)
    lines = []
    w = lines.append
    w("排期 · %s · 共 %d 周（%d 天）" % (sc["level"], sc["weeks"], sc["days"]))
    if sc["start"]:
        w("起始日：%s" % sc["start"])
    w("")
    if sc["start"]:
        w("| 阶段 | 占比 | 天数 | 起止周 | 日期区间 | 门禁 |")
        w("|---|---|---|---|---|---|")
        for it in sc["items"]:
            w("| %s %s | %s | %d | W%d–W%d | %s → %s | %s |" % (
                it["code"], it["name"], it["share"], it["days"],
                it["start_week"], it["end_week"], it["start_date"], it["end_date"], it["gate"]))
    else:
        w("| 阶段 | 占比 | 天数 | 起止周 | 门禁 |")
        w("|---|---|---|---|---|")
        for it in sc["items"]:
            w("| %s %s | %s | %d | W%d–W%d | %s |" % (
                it["code"], it["name"], it["share"], it["days"],
                it["start_week"], it["end_week"], it["gate"]))
    w("")
    w("> 天数按工作量占比分配，已用最大余额法对齐总天数。S2 证据地图占比最高，压不得。")
    return "\n".join(lines)


def stages_json(level="standard"):
    key = get_level(level)
    out = []
    for code in LEVELS[key]["stages"]:
        s = stage_by_code(code)
        out.append({
            "code": s["code"],
            "name": s["name"],
            "en": s["en"],
            "goal": s["goal"],
            "actions": s["actions"],
            "artifacts": s["artifacts"],
            "gate": s["gate"],
            "gate_name": GATES[s["gate"]]["name"],
            "gate_criteria": GATES[s["gate"]]["criteria"],
            "share": s["share"],
        })
    return {"level": key, "evidence_min": LEVELS[key]["evidence_min"],
            "deliverable": LEVELS[key]["deliverable"], "stages": out}


if __name__ == "__main__":
    sys.stdout.write(build_plan("示例：研究主题", "quick")[:400] + "\n…\n")
