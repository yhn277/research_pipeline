#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""research-pipeline MCP server。

传输：stdio，换行分隔的 JSON-RPC 2.0。
依赖：仅 Python 3.8+ 标准库。不联网、不执行外部命令、只在 audit 工具中读取用户指定目录。

手动测试：
    echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python server.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))

import pipeline_core as core  # noqa: E402
import evidence as evidence_mod  # noqa: E402
import lint as lint_mod  # noqa: E402

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "research-pipeline"
SERVER_VERSION = "0.1.0"

TOOLS = [
    {
        "name": "plan_pipeline",
        "description": (
            "根据研究主题生成一份可执行的研究流水线计划（pipeline.md 全文）。"
            "输出包含：命题模板、假设表、阶段计划表、逐条门禁清单、能力调用建议、风险与退路。"
            "适用于用户有一个研究选题但不知道从哪开始、分几步走、每步产出什么的时候。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "研究主题或方向，4-200 字"},
                "level": {
                    "type": "string",
                    "enum": ["quick", "standard", "deep"],
                    "description": "规模：quick 课程作业 / standard 期刊投稿 / deep 基金课题。默认 standard",
                },
                "venue": {"type": "string", "description": "目标载体，如「期刊论文」「硕士学位论文」"},
                "weeks": {"type": "integer", "description": "总周数，不填按规模默认"},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "list_stages",
        "description": (
            "列出某一规模下的全部阶段、每阶段动作、产出文件与门禁判据，返回结构化 JSON。"
            "用于只想看阶段骨架、不需要完整计划文档的场合。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "level": {
                    "type": "string",
                    "enum": ["quick", "standard", "deep"],
                    "description": "规模，默认 standard",
                }
            },
        },
    },
    {
        "name": "build_timeline",
        "description": (
            "按各阶段工作量占比把总周数切成天，返回可直接贴进计划文件的排期表（Markdown）。"
            "用于用户已经定了截止时间、需要知道每段该花多久的场合。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "level": {"type": "string", "enum": ["quick", "standard", "deep"],
                          "description": "规模，默认 standard"},
                "weeks": {"type": "integer", "description": "总周数，不填按规模默认"},
                "start": {"type": "string", "description": "起始日期 YYYY-MM-DD，可选"},
            },
        },
    },
    {
        "name": "lint_artifact",
        "description": (
            "对项目里的 Markdown 产物做文本级门禁检查：缺哪个必填小节、有没有"
            "「显然/众所周知」这类不可核查表述、图表编号是否连续、结论有没有标证据行号、"
            "有没有残留占位符。只读取目录。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string", "description": "项目目录的绝对路径"},
            },
            "required": ["project_dir"],
        },
    },
    {
        "name": "analyze_evidence",
        "description": (
            "分析证据表 CSV：条数是否达标、支持/反对分布、一手二手比例、重复来源、"
            "字段是否填全，并给出 G2 证据关是否通过的判定。只读文件。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "csv_path": {"type": "string", "description": "证据表 CSV 的绝对路径"},
                "min_rows": {"type": "integer", "description": "最少条数，默认 15"},
            },
            "required": ["csv_path"],
        },
    },
    {
        "name": "audit_pipeline",
        "description": (
            "体检一个研究项目目录：按阶段检查产物文件是否就位、内容是否过简，"
            "输出通过/缺失表格。只读取目录，不修改任何文件。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string", "description": "项目目录的绝对路径"},
                "level": {
                    "type": "string",
                    "enum": ["quick", "standard", "deep"],
                    "description": "规模，默认 standard",
                },
            },
            "required": ["project_dir"],
        },
    },
]


def _text(s, is_error=False):
    return {"content": [{"type": "text", "text": s}], "isError": bool(is_error)}


def call_tool(name, args):
    args = args or {}
    if name == "plan_pipeline":
        topic = args.get("topic", "")
        level = args.get("level", "standard")
        venue = args.get("venue", "未指定")
        weeks = args.get("weeks")
        try:
            return _text(core.build_plan(topic, level, venue, weeks))
        except ValueError as e:
            return _text("参数错误：%s" % e, is_error=True)

    if name == "list_stages":
        level = args.get("level", "standard")
        try:
            data = core.stages_json(level)
        except ValueError as e:
            return _text("参数错误：%s" % e, is_error=True)
        return _text(json.dumps(data, ensure_ascii=False, indent=2))

    if name == "build_timeline":
        try:
            return _text(core.schedule_text(
                args.get("level", "standard"), args.get("weeks"), args.get("start")))
        except ValueError as e:
            return _text("参数错误：%s" % e, is_error=True)

    if name == "lint_artifact":
        path = args.get("project_dir", "")
        if not path:
            return _text("缺少参数 project_dir", is_error=True)
        if not os.path.isdir(path):
            return _text("目录不存在：%s" % path, is_error=True)
        return _text(lint_mod.lint_text(path))

    if name == "analyze_evidence":
        path = args.get("csv_path", "")
        if not path:
            return _text("缺少参数 csv_path", is_error=True)
        try:
            return _text(evidence_mod.report_text(path, int(args.get("min_rows", 15))))
        except FileNotFoundError as e:
            return _text(str(e), is_error=True)
        except (TypeError, ValueError) as e:
            return _text("参数错误：%s" % e, is_error=True)

    if name == "audit_pipeline":
        path = args.get("project_dir", "")
        level = args.get("level", "standard")
        if not path:
            return _text("缺少参数 project_dir", is_error=True)
        if not os.path.isdir(path):
            return _text("目录不存在：%s" % path, is_error=True)
        try:
            return _text(core.audit_text(path, level))
        except ValueError as e:
            return _text("参数错误：%s" % e, is_error=True)

    return _text("未知工具：%s" % name, is_error=True)


def handle(req):
    """返回响应 dict，或 None（通知类、无需响应）。"""
    if not isinstance(req, dict):
        return _err(None, -32600, "无效请求：不是对象")

    method = req.get("method")
    req_id = req.get("id")
    is_notification = "id" not in req

    if method == "initialize":
        result = {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
        }
        return None if is_notification else _ok(req_id, result)

    if method in ("notifications/initialized", "initialized"):
        return None

    if method == "ping":
        return None if is_notification else _ok(req_id, {})

    if method == "tools/list":
        return None if is_notification else _ok(req_id, {"tools": TOOLS})

    if method == "tools/call":
        params = req.get("params") or {}
        name = params.get("name")
        if not name:
            return None if is_notification else _err(req_id, -32602, "缺少 params.name")
        try:
            result = call_tool(name, params.get("arguments"))
        except Exception as e:  # noqa: BLE001 保住服务不因单个工具崩溃
            result = _text("工具执行失败：%s: %s" % (type(e).__name__, e), is_error=True)
        return None if is_notification else _ok(req_id, result)

    if method in ("resources/list", "prompts/list"):
        key = "resources" if method.startswith("resources") else "prompts"
        return None if is_notification else _ok(req_id, {key: []})

    if is_notification:
        return None
    return _err(req_id, -32601, "未实现的方法：%s" % method)


def _ok(req_id, result):
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _err(req_id, code, message):
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _encode(obj):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8") + b"\n"


def main():
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    out = sys.stdout.buffer

    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as e:
            out.write(_encode(_err(None, -32700, "解析失败：%s" % e)))
            out.flush()
            continue

        if isinstance(req, list):
            batch = [handle(r) for r in req]
            batch = [b for b in batch if b is not None]
            if not batch:
                continue
            out.write(_encode(batch))
            out.flush()
            continue

        resp = handle(req)
        if resp is None:
            continue
        out.write(_encode(resp))
        out.flush()

    return 0


if __name__ == "__main__":
    sys.exit(main())
