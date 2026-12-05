#!/usr/bin/env python3
"""Local-First Interactive Web Workbench for v3.0 Video Prompt Extractor (http://127.0.0.1:8788)."""
import json, os, subprocess, sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATES_DIR = os.path.join(REPO_ROOT, "templates")
HTML_FILE = os.path.join(os.path.dirname(__file__), "index.html")
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
from audit_prompt_md import audit_text

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, data, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self._send(204, b"")

    def do_GET(self):
        p = urlparse(self.path).path
        if p in ("/", "/index.html"):
            with open(HTML_FILE, "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if p == "/api/templates":
            os.makedirs(TEMPLATES_DIR, exist_ok=True)
            out = []
            for tid in sorted(os.listdir(TEMPLATES_DIR)):
                fp = os.path.join(TEMPLATES_DIR, tid, "prompt.md")
                if os.path.isfile(fp):
                    with open(fp, encoding="utf-8") as f:
                        out.append({"template_id": tid, "content": f.read()})
            return self._send(200, json.dumps({"templates": out}, ensure_ascii=False).encode())
        self._send(404, b'{"error":"not found"}')

    def do_POST(self):
        ln = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(ln).decode("utf-8")) if ln else {}
        p = urlparse(self.path).path

        if p == "/api/audit":
            return self._send(200, json.dumps(audit_text(body.get("content", "")), ensure_ascii=False).encode())

        if p == "/api/templates":
            tid = "".join(c for c in body.get("template_id", "") if c.isalnum() or c in ("-", "_"))
            if not tid:
                return self._send(400, b'{"error":"invalid template_id"}')
            tdir = os.path.join(TEMPLATES_DIR, tid)
            os.makedirs(tdir, exist_ok=True)
            with open(os.path.join(tdir, "prompt.md"), "w", encoding="utf-8") as f:
                f.write(body.get("content", ""))
            return self._send(200, json.dumps({"status": "saved", "template_id": tid, "audit": audit_text(body.get("content", ""))}, ensure_ascii=False).encode())

        if p == "/api/build-dist":
            proc = subprocess.run([sys.executable, os.path.join(REPO_ROOT, "scripts/build_dist.py")], capture_output=True, text=True)
            return self._send(200, (proc.stdout or proc.stderr).encode())

        if p == "/api/git-commit":
            msg = body.get("message", "chore: update 5-domain prompt templates")
            subprocess.run(["git", "add", "templates", "core", "skills"], cwd=REPO_ROOT, check=False)
            c = subprocess.run(["git", "commit", "-m", msg], cwd=REPO_ROOT, capture_output=True, text=True)
            return self._send(200, json.dumps({"stdout": c.stdout, "stderr": c.stderr}, ensure_ascii=False).encode())

        self._send(404, b'{"error":"not found"}')

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8788"))
    print(f"v3.0 Video Prompt Extractor Workbench running at http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
