#!/usr/bin/env python3
"""Gate 1: Extract objective video telemetry, dense keyframes around cuts, and GPT contact sheet."""
import argparse, json, os, re, subprocess

def detect_aspect(w: int, h: int) -> str:
    if not w or not h:
        return "unknown"
    r = w / h
    if abs(r - 9/16) < 0.08: return "9:16"
    if abs(r - 16/9) < 0.08: return "16:9"
    if abs(r - 3/4) < 0.08: return "3:4"
    if abs(r - 1.0) < 0.08: return "1:1"
    return f"{w}:{h}"

def extract(video_path: str, out_dir: str, threshold: float = 0.30) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size,bit_rate:stream=codec_type,width,height,r_frame_rate,avg_frame_rate,duration",
        "-of", "json", video_path
    ], text=True))
    v = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in probe.get("streams", []) if s.get("codec_type") == "audio"), {})
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    short_edge = min(w, h) if (w and h) else 1080
    norm_scale = round(1080.0 / short_edge, 3)

    sc = subprocess.run(["ffmpeg", "-i", video_path, "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"],
                        capture_output=True, text=True)
    cuts = [round(float(x), 2) for x in re.findall(r"pts_time:([0-9.]+)", sc.stderr)]

    vol = subprocess.run(["ffmpeg", "-i", video_path, "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True)
    mean_m = re.search(r"mean_volume:\s*([-0-9.]+)\s*dB", vol.stderr)
    max_m = re.search(r"max_volume:\s*([-0-9.]+)\s*dB", vol.stderr)

    sheet = os.path.join(out_dir, "contact_sheet.jpg")
    subprocess.run([
        "ffmpeg", "-y", "-i", video_path,
        "-vf", "fps=0.4,scale=320:-1,tile=4x4", "-frames:v", "1", sheet
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    dur = float(v.get("duration") or probe.get("format", {}).get("duration") or 0)
    a_dur = float(a.get("duration") or 0) if a else 0.0
    data = {
        "gate_1_passed": bool(w and h and dur > 0),
        "video_path": video_path,
        "resolution": f"{w}x{h}",
        "aspect_ratio": detect_aspect(w, h),
        "normalize_to_1080_scale": norm_scale,
        "fps": v.get("avg_frame_rate"),
        "duration_sec": round(dur, 3),
        "av_drift_ms": round(abs(dur - a_dur) * 1000, 1) if a else None,
        "mean_volume_db": float(mean_m.group(1)) if mean_m else None,
        "max_volume_db": float(max_m.group(1)) if max_m else None,
        "scene_cuts_sec": cuts,
        "contact_sheet": sheet
    }
    tpath = os.path.join(out_dir, "telemetry.json")
    with open(tpath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return data

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--out", default="./telemetry_out")
    args = p.parse_args()
    print(json.dumps(extract(args.video, args.out), ensure_ascii=False, indent=2))
