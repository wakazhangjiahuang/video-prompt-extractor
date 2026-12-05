#!/usr/bin/env python3
"""Build the Pages workbench registry from the canonical Markdown and PDF files."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_prompt_md import audit_text

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "workbench/registry.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def markdown(path):
    raw = (ROOT / path).read_bytes()
    return {"path": path, "sha256": digest(raw), "content": raw.decode("utf-8")}


def build_registry():
    config = json.loads((ROOT / "workbench.config.json").read_text(encoding="utf-8"))
    architecture = config["architecture"]
    pdf = architecture["pdf"]
    assets = {
        "pdf": {"path": pdf, "sha256": digest((ROOT / pdf).read_bytes())},
        "architecture": markdown(architecture["notes"]),
        "protocol": markdown(architecture["protocol"]),
        "skill": markdown(architecture["skill"]),
    }
    files = {path.parent.name: path for path in (ROOT / "templates").glob("*/prompt.md") if path.is_file()}
    catalog = {item["id"]: item for item in config["catalog"]}
    for item in catalog:
        if item not in files:
            raise ValueError(f"找不到模板源文件 {item}")
    templates = []
    for key in [*catalog, *(key for key in sorted(files) if key not in catalog)]:
        doc = markdown(files[key].relative_to(ROOT).as_posix())
        title = doc["content"].splitlines()[0].lstrip("# ")
        entry = catalog.get(key, {"id": key, "title": title, "tags": []})
        templates.append({**entry, **doc, "audit": audit_text(doc["content"])})
    data = {"version": 1, "assets": assets, "templates": templates}
    data["revision"] = digest(json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8"))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = build_registry()
    expected = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != expected:
            raise SystemExit("网页索引已过期。请先运行 python3 scripts/build_workbench.py")
    else:
        OUTPUT.write_text(expected, encoding="utf-8")
    print(f"{len(data['templates'])} 个档案 · {data['revision'][:12]}")


if __name__ == "__main__":
    main()
