#!/usr/bin/env python3
"""Build a self-contained skill, private plugin archive, GPT pack, and local MCP config."""
import json, os, shutil, zipfile
from pathlib import Path

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST = os.path.join(REPO_ROOT, "dist")
SKILL_SRC = os.path.join(REPO_ROOT, "skills", "video-prompt-extractor")
MCP_SCRIPT = os.path.join(REPO_ROOT, "mcp_server", "prompt_kb_mcp.py")

SUPPORT_FILES = (
    "core/5_domain_protocol.md",
    "scripts/extract_telemetry.py",
    "scripts/audit_prompt_md.py",
    "templates/ai_packaging_demo_42s/prompt.md",
    "templates/capsule_list_frosted/prompt.md",
)


def build_skill_packages():
    source = Path(SKILL_SRC)
    dist = Path(DIST)
    skill = dist / source.name
    files = {
        file.relative_to(source).as_posix(): file
        for file in sorted(source.rglob("*"))
        if file.is_file() and "__pycache__" not in file.parts
        and not file.name.startswith(".") and file.suffix != ".pyc"
    }
    files.update({path: Path(REPO_ROOT) / path for path in SUPPORT_FILES})
    for path, source_file in files.items():
        target = skill / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_file, target)

    portable = dist / "video-prompt-extractor-plugin.zip"
    with zipfile.ZipFile(portable, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(Path(REPO_ROOT) / "plugin.json", "plugin.json")
        for path, source_file in files.items():
            archive.write(source_file, f"skills/{skill.name}/{path}")

    skill_zip = dist / "gemini_workbuddy_skill.zip"
    with zipfile.ZipFile(skill_zip, "w", zipfile.ZIP_DEFLATED) as archive:
        for path, source_file in files.items():
            archive.write(source_file, path)
    return skill, portable, skill_zip


def main():
    os.makedirs(DIST, exist_ok=True)
    codex_skill, portable_plugin, skill_zip = build_skill_packages()

    # 2. ChatGPT Custom GPT / Projects pack
    gpt_dir = os.path.join(DIST, "gpt_knowledge_pack")
    os.makedirs(os.path.join(gpt_dir, "knowledge"), exist_ok=True)
    with open(os.path.join(SKILL_SRC, "SKILL.md"), encoding="utf-8") as f:
        skill_body = f.read()
    with open(os.path.join(gpt_dir, "gpt_instructions.md"), "w", encoding="utf-8") as f:
        f.write("# ChatGPT Custom GPT / Project Instructions\n\n"
                "使用当前会话确实能读取的材料。无法直接读取视频时，可用用户提供的关键帧和取证 JSON。"
                "审阅已有 prompt.md 时可直接验稿。\n\n" + skill_body.split("---", 2)[-1].lstrip())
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
        "codex_skill_dir": str(codex_skill),
        "chatgpt_plugin_zip": str(portable_plugin),
        "gemini_workbuddy_skill_zip": str(skill_zip),
        "gpt_knowledge_pack": gpt_dir,
        "mcp_config_local": mcp_path
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
