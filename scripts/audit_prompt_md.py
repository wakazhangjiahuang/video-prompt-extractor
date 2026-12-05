#!/usr/bin/env python3
"""Gate 2: Automated static audit for v3.0 5-Domain prompt.md files."""
import argparse, json, re, sys

def audit_text(md: str) -> dict:
    checks = []
    # 1. Zero hardcoded absolute timestamps (e.g. 00:14)
    abs_ts = re.findall(r"(?<![0-9])0[0-9]:[0-5][0-9](?![0-9])", md)
    checks.append({
        "name": "zero_hardcoded_timestamps",
        "passed": len(abs_ts) == 0,
        "detail": f"Found {len(abs_ts)} absolute timestamps: {abs_ts[:5]}" if abs_ts else "Clean"
    })
    # 2. All 5 Domains present
    domains = ["域 1", "域 2", "域 3", "域 4", "域 5"]
    missing_d = [d for d in domains if d not in md]
    checks.append({
        "name": "five_domains_complete",
        "passed": len(missing_d) == 0,
        "detail": f"Missing: {missing_d}" if missing_d else "All 5 domains present"
    })
    # 3. Z-Index protocol present
    has_z = ("Z-Index" in md or "z_index" in md) and all(f"L{level}" in md for level in range(5))
    checks.append({"name": "z_index_protocol", "passed": has_z, "detail": "OK" if has_z else "Missing L0-L4 Z-Index protocol"})
    # 4. Measured vs Approximated distinction
    has_ma = ("实测" in md) and ("近似" in md)
    checks.append({"name": "measured_vs_approx_labeled", "passed": has_ma, "detail": "OK" if has_ma else "Must distinguish Measured vs Approximated"})
    # 5. Cutout prerequisite & fallback check
    mentions_cutout = ("抠像" in md or "cutout_required" in md)
    has_fallback = ("降级" in md or "fallback_module" in md or "无需" in md)
    checks.append({
        "name": "cutout_fallback_declared",
        "passed": (not mentions_cutout) or has_fallback,
        "detail": "OK" if ((not mentions_cutout) or has_fallback) else "Cutout mentioned without pure-overlay fallback"
    })
    return {"passed": all(c["passed"] for c in checks), "checks": checks}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("md_file")
    args = p.parse_args()
    with open(args.md_file, encoding="utf-8") as f:
        res = audit_text(f.read())
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["passed"] else 1)
