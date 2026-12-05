#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo "Launching v3.0 Interactive Workbench -> http://127.0.0.1:8788"
python3 server.py
