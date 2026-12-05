#!/usr/bin/env python3
"""Zero-dependency stdio MCP server for v3.0 5-Domain Prompt KB & Gate 2 Audit."""
import json, os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts")))
from audit_prompt_md import audit_text

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATES_DIR = os.path.join(REPO_ROOT, "templates")

TOOLS = [
    {"name": "list_prompt_templates", "description": "List all 5-Domain prompt.md templates in templates/", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "get_prompt_md", "description": "Read a specific prompt.md by template_id", "inputSchema": {"type": "object", "required": ["template_id"], "properties": {"template_id": {"type": "string"}}}},
    {"name": "save_prompt_md", "description": "Save a new or updated prompt.md into templates/<template_id>/prompt.md after Gate 2 audit", "inputSchema": {"type": "object", "required": ["template_id", "md_content"], "properties": {"template_id": {"type": "string"}, "md_content": {"type": "string"}}}},
    {"name": "audit_prompt_md", "description": "Run Gate 2 static audit on raw prompt.md content", "inputSchema": {"type": "object", "required": ["md_content"], "properties": {"md_content": {"type": "string"}}}}
]

def call_tool(name: str, args: dict) -> dict:
    if name == "list_prompt_templates":
        os.makedirs(TEMPLATES_DIR, exist_ok=True)
        items = []
        for tid in sorted(os.listdir(TEMPLATES_DIR)):
            p = os.path.join(TEMPLATES_DIR, tid, "prompt.md")
            if os.path.isfile(p):
                with open(p, encoding="utf-8") as f:
                    title = f.readline().strip().lstrip("# ")
                items.append({"template_id": tid, "title": title, "path": f"templates/{tid}/prompt.md"})
        return {"templates": items}
    if name == "get_prompt_md":
        tid = os.path.basename(args["template_id"])
        p = os.path.join(TEMPLATES_DIR, tid, "prompt.md")
        if not os.path.isfile(p):
            return {"error": f"Template not found: {tid}"}
        with open(p, encoding="utf-8") as f:
            return {"template_id": tid, "content": f.read()}
    if name == "audit_prompt_md":
        return audit_text(args.get("md_content", ""))
    if name == "save_prompt_md":
        tid = "".join(c for c in args["template_id"] if c.isalnum() or c in ("-", "_"))
        if not tid:
            return {"error": "Invalid template_id"}
        audit = audit_text(args["md_content"])
        if not audit["passed"]:
            return {"error": "Gate 2 audit failed", "gate_2_audit": audit}
        tdir = os.path.join(TEMPLATES_DIR, tid)
        os.makedirs(tdir, exist_ok=True)
        with open(os.path.join(tdir, "prompt.md"), "w", encoding="utf-8") as f:
            f.write(args["md_content"])
        return {"status": "saved", "template_id": tid, "gate_2_audit": audit}
    return {"error": f"Unknown tool: {name}"}

def handle(msg: dict):
    rid, m = msg.get("id"), msg.get("method")
    if m == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "video-prompt-kb-mcp", "version": "3.0.0"}}}
    if m == "notifications/initialized":
        return None
    if m == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if m == "tools/call":
        p = msg.get("params", {})
        res = call_tool(p.get("name", ""), p.get("arguments", {}))
        return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {m}"}}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle(json.loads(line))
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
