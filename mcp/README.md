# MCP 层说明

这一层把 skill 的核心能力暴露成 MCP 工具，好让别的 agent 或工作流直接调用，不必读整份 SKILL.md。

**它不联网，不执行外部命令，不写文件。** 三个工具里只有 `audit_pipeline` 会读磁盘，且只读用户显式指定的目录。

## 六个工具

| 工具 | 作用 | 参数 |
|---|---|---|
| `plan_pipeline` | 生成完整 `pipeline.md` 正文 | `topic`（必填）、`level`、`venue`、`weeks` |
| `list_stages` | 返回阶段与门禁的结构化 JSON | `level` |
| `build_timeline` | 按占比把周数切成天，输出排期表 | `level`、`weeks`、`start` |
| `lint_artifact` | 文本级门禁检查 | `project_dir`（必填） |
| `analyze_evidence` | 证据表质量分析与 G2 判定 | `csv_path`（必填）、`min_rows` |
| `audit_pipeline` | 体检各阶段产物是否就位 | `project_dir`（必填）、`level` |

**六个工具全部只读。** 不写文件、不发请求、不执行外部命令。生成类工具（`plan_pipeline`、`build_timeline`）只返回文本，落盘由调用方决定。

## 接入

把 `mcp.json.example` 复制进 WorkBuddy 的 `~/.workbuddy/mcp.json`，把 `args` 里的路径换成你本机的绝对路径。

Windows 上如果 `python` 不在 PATH，把 `command` 换成 `python3` 或解释器绝对路径。

```json
{
  "mcpServers": {
    "research-pipeline": {
      "command": "python",
      "args": ["C:/path/to/research-pipeline/mcp/server.py"]
    }
  }
}
```

写完配置后需要重启会话或在连接器管理里信任该服务，它才会被加载。

## 自测

不用任何 MCP 客户端，直接管道喂 JSON-RPC 就能验：

```bash
# 列出工具
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | python server.py
```

```bash
# 调一个工具
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"list_stages","arguments":{"level":"quick"}}}' \
  | python server.py
```

## 协议细节

- 传输：stdio，换行分隔 JSON-RPC 2.0
- 协议版本：`2024-11-05`
- 支持：`initialize`、`ping`、`tools/list`、`tools/call`、`resources/list`（空）、`prompts/list`（空）
- 通知（无 `id`）不返回响应
- 批量请求（JSON 数组）支持
- 单个工具抛异常不会杀掉进程，会以 `isError: true` 返回
