#!/usr/bin/env python3
"""Build clean multi-platform distributions: Gemini/WorkBuddy skill.zip, GPT pack, and absolute-path MCP config."""
import json, os, shutil, zipfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST = os.path.join(REPO_ROOT, "dist")
SKILL_SRC = os.path.join(REPO_ROOT, "skills", "video-prompt-extractor")
MCP_SCRIPT = os.path.join(REPO_ROOT, "mcp_server", "prompt_kb_mcp.py")

def main():
    os.makedirs(DIST, exist_ok=True)

    # 1. Clean Gemini / WorkBuddy Skill ZIP (zero __pycache__ / .pyc!)
    skill_zip = os.path.join(DIST, "gemini_workbuddy_skill.zip")
    with zipfile.ZipFile(skill_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(SKILL_SRC):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for fn in sorted(files):
                if fn.endswith(".pyc") or fn == ".DS_Store":
                    continue
                full = os.path.join(root, fn)
                zf.write(full, os.path.relpath(full, SKILL_SRC))

        for rel in ("core/5_domain_protocol.md", "scripts/extract_telemetry.py", "scripts/audit_prompt_md.py",
                    "templates/ai_packaging_demo_42s/prompt.md", "templates/capsule_list_frosted/prompt.md"):
            zf.write(os.path.join(REPO_ROOT, rel), rel)

    # 2. ChatGPT Custom GPT / Projects pack
    gpt_dir = os.path.join(DIST, "gpt_knowledge_pack")
    os.makedirs(os.path.join(gpt_dir, "knowledge"), exist_ok=True)
    with open(os.path.join(SKILL_SRC, "SKILL.md"), encoding="utf-8") as f:
        skill_body = f.read()
    with open(os.path.join(gpt_dir, "gpt_instructions.md"), "w", encoding="utf-8") as f:
        f.write("# ChatGPT Custom GPT / Project Instructions\n\n"
                "注意：ChatGPT 非原生 60fps 视频流模型，请先要求用户运行 `scripts/extract_telemetry.py <video.mp4>` "
                "并上传生成的 `contact_sheet.jpg` 和 `telemetry.json`，再按以下 5 域协议生成 `prompt.md`。\n\n" + skill_body)
    shutil.copy2(os.path.join(REPO_ROOT, "core/5_domain_protocol.md"), os.path.join(gpt_dir, "knowledge/5_domain_protocol.md"))
    shutil.copy2(os.path.join(REPO_ROOT, "templates/ai_packaging_demo_42s/prompt.md"), os.path.join(gpt_dir, "knowledge/example_42s_prompt.md"))

    shutil.copy2(os.path.join(REPO_ROOT, "templates/capsule_list_frosted/prompt.md"), os.path.join(gpt_dir, "knowledge/example_capsule_prompt.md"))
    os.makedirs(os.path.join(gpt_dir, "scripts"), exist_ok=True)
    for filename in ("extract_telemetry.py", "audit_prompt_md.py"):
        shutil.copy2(os.path.join(REPO_ROOT, "scripts", filename), os.path.join(gpt_dir, "scripts", filename))

    # 3. Local MCP config with exact ABSOLUTE path (fixes relative-path failures!)
    mcp_cfg = {
        "mcpServers": {
            "video-prompt-kb-mcp": {
                "command": "python3",
                "args": [MCP_SCRIPT],
                "description": "v3.0 5-Domain Video Prompt KB & Gate-2 Audit MCP Server"
            }
        }
    }
    mcp_path = os.path.join(DIST, "mcp_config.local.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump(mcp_cfg, f, ensure_ascii=False, indent=2)

    print(json.dumps({
        "status": "built",
        "gemini_workbuddy_skill_zip": skill_zip,
        "gpt_knowledge_pack": gpt_dir,
        "mcp_config_local": mcp_path
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
