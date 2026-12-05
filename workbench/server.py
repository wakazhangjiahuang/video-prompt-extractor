#!/usr/bin/env python3
"""Serve the same workbench locally, with repository write operations on loopback."""
import argparse
import json
import mimetypes
import os
import re
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_prompt_md import audit_text
from build_workbench import build_registry

WORKBENCH_FILES = {"index.html", "app.js", "styles.css", "markdown.js"}
ASSETS = {
    "index.html", "docs/index.html", "docs/architecture.md",
    "assets/videotopromptmdarchitecturev3a4.pdf", "core/5_domain_protocol.md",
    "skills/video-prompt-extractor/SKILL.md",
    *(f"workbench/{name}" for name in WORKBENCH_FILES),
}


class Handler(BaseHTTPRequestHandler):
    def send_data(self, code, body, content_type):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, code, payload):
        self.send_data(code, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        path = unquote(urlsplit(self.path).path).lstrip("/")
        if path == "api/templates":
            return self.send_json(200, {"templates": [
                {"template_id": item["id"], "content": item["content"]} for item in build_registry()["templates"]
            ]})
        if path == "workbench/registry.json":
            return self.send_json(200, {**build_registry(), "local": True})
        if path in ("", "docs/", "workbench/"):
            path += "index.html"
        if path not in ASSETS and not re.fullmatch(r"templates/[\w-]+/prompt\.md", path):
            return self.send_json(404, {"error": "找不到该资料。"})
        asset = (ROOT / path).resolve()
        if not asset.is_relative_to(ROOT) or not asset.is_file():
            return self.send_json(404, {"error": "找不到该资料。"})
        content_type = mimetypes.guess_type(asset.name)[0] or "application/octet-stream"
        if asset.suffix == ".md":
            content_type = "text/markdown"
        if content_type.startswith(("text/", "application/javascript")):
            content_type += "; charset=utf-8"
        self.send_data(200, asset.read_bytes(), content_type)

    def do_HEAD(self):
        self.do_GET()

    def do_POST(self):
        host = self.headers.get("Host", "")
        port = self.server.server_port
        origin = self.headers.get("Origin")
        if host not in {f"127.0.0.1:{port}", f"localhost:{port}"} or (origin and origin != f"http://{host}"):
            return self.send_json(403, {"error": "此操作仅在本地工作台可用。"})
        if self.headers.get_content_type() != "application/json":
            return self.send_json(415, {"error": "请求需要使用 JSON。"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4_000_000:
                raise ValueError("请求正文为空或超过 4 MB。")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("请求正文需要是 JSON 对象。")
            self.apply_change(urlsplit(self.path).path, payload)
        except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
            self.send_json(400, {"error": str(error)})

    def apply_change(self, path, data):
        if path in ("/api/audit", "/api/templates"):
            content = data.get("content", "")
            if not isinstance(content, str):
                raise TypeError("Markdown 正文必须是文本。")
            audit = audit_text(content)
            if path == "/api/audit":
                return self.send_json(200, audit)
            key = data["template_id"]
            if not isinstance(key, str) or not re.fullmatch(r"[\w-]{1,80}", key):
                raise ValueError("模板 ID 需为 1 至 80 位字母、数字、下划线或短横线。")
            if not audit["passed"]:
                return self.send_json(422, {"error": "请先通过 Gate 2 再保存到模板库。", "audit": audit})
            target = ROOT / "templates" / key / "prompt.md"
            if not target.resolve().is_relative_to((ROOT / "templates").resolve()):
                raise ValueError("模板路径超出模板库。")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            return self.send_json(200, {"status": "saved", "template_id": key, "audit": audit})
        if path == "/api/build-dist":
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build_dist.py")],
                                    cwd=ROOT, check=True, capture_output=True, text=True, timeout=30)
            return self.send_json(200, json.loads(result.stdout))
        if path == "/api/git-commit":
            subprocess.run([sys.executable, str(ROOT / "scripts/build_workbench.py")],
                           cwd=ROOT, check=True, capture_output=True, timeout=20)
            paths = ["templates", "workbench/registry.json"]
            subprocess.run(["git", "add", "--", *paths], cwd=ROOT, check=True, timeout=20)
            result = subprocess.run(["git", "commit", "-m", "chore: update v3.0 prompt templates", "--", *paths],
                                    cwd=ROOT, capture_output=True, text=True, timeout=30)
            return self.send_json(200, {"status": "committed", "output": result.stdout}) if not result.returncode else self.send_json(
                409, {"error": result.stdout.strip() or result.stderr.strip() or "暂无可提交的模板修改。"}
            )
        self.send_json(404, {"error": "找不到此操作。"})


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8788")))
    port = arguments.parse_args().port
    print(f"Video Prompt Extractor Workbench: http://127.0.0.1:{port}/workbench/")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
