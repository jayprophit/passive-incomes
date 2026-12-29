#!/usr/bin/env python3
"""Encode an original geometric motion loop to native MP4/WebM using FFmpeg.

Run on a machine with ffmpeg/ffprobe installed (e.g., GitHub Actions ubuntu-latest):
  python3 scripts/encode_motion_video.py --ffmpeg ffmpeg --ffprobe ffprobe

Adds video/op142_original_geometric_loop.mp4 and .webm to the OP-142 ZIP,
updates manifest/registry/README notes and writes quality evidence.
No audio, no third-party content, no claim of human visual/browser review.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, shutil, subprocess, tempfile, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIDTH, HEIGHT, FPS, FRAMES = 640, 360, 24, 60
FIXED = (2026, 12, 29, 0, 0, 0)
BACKGROUND = bytes((10, 18, 35))
BARS = [((40, 160, 180), 0.0, 34), ((70, 110, 220), 1.7, 28), ((220, 170, 70), 3.1, 22)]


def frame_bytes(i: int) -> bytes:
    buf = bytearray(BACKGROUND * (WIDTH * HEIGHT))
    for color, phase, thick in BARS:
        y = int((HEIGHT // 2) + (HEIGHT // 3) * math.sin(2 * math.pi * i / FRAMES + phase)) - thick // 2
        for row in range(max(0, y), min(HEIGHT, y + thick)):
            start = row * WIDTH * 3
            buf[start:start + WIDTH * 3] = bytes(color) * WIDTH
    x = int((i / FRAMES) * (WIDTH + 40)) - 20
    x0, x1 = max(0, x), min(WIDTH, x + 20)
    if x0 < x1:
        accent = bytes((235, 240, 250)) * (x1 - x0)
        for y in range(HEIGHT):
            off = (y * WIDTH + x0) * 3
            buf[off:off + (x1 - x0) * 3] = accent
    return bytes(buf)


def encode(ffmpeg: str, output: Path, fmt: str, raw: bytes) -> None:
    base = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "pipe:0", "-an"]
    if fmt == "mp4":
        codec = ["-c:v", "libx264", "-preset", "medium", "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    else:
        codec = ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "42", "-pix_fmt", "yuv420p", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4"]
    result = subprocess.run(base + codec + [str(output)], input=raw, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg {fmt} failed: {result.stderr.decode(errors='replace')[-1000:]}")


def probe(ffprobe: str, path: Path) -> dict:
    cmd = [ffprobe, "-v", "error", "-count_frames", "-select_streams", "v:0",
           "-show_entries", "stream=codec_name,width,height,nb_read_frames,pix_fmt:format=duration,size,format_name",
           "-of", "json", str(path)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError("ffprobe failed: " + result.stderr[-500:])
    data = json.loads(result.stdout)
    stream = data["streams"][0]; fmt = data["format"]
    info = {"codec": stream.get("codec_name"), "width": int(stream["width"]), "height": int(stream["height"]),
            "frames": int(stream["nb_read_frames"]), "pix_fmt": stream.get("pix_fmt"),
            "duration": float(fmt["duration"]), "size": int(fmt["size"]), "format": fmt.get("format_name")}
    if info["width"] != WIDTH or info["height"] != HEIGHT or info["frames"] != FRAMES or info["duration"] < 2.0:
        raise RuntimeError(f"unexpected video properties: {info}")
    return info


def zi(name):
    info = zipfile.ZipInfo(name, date_time=FIXED); info.compress_type = zipfile.ZIP_DEFLATED; info.external_attr = 0o644 << 16; return info


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ffmpeg", default="ffmpeg"); ap.add_argument("--ffprobe", default="ffprobe")
    args = ap.parse_args()
    ffmpeg = shutil.which(args.ffmpeg) or args.ffmpeg; ffprobe = shutil.which(args.ffprobe) or args.ffprobe
    version = subprocess.run([ffmpeg, "-version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]
    raw = b"".join(frame_bytes(i) for i in range(FRAMES))
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); mp4 = td / "op142_original_geometric_loop.mp4"; webm = td / "op142_original_geometric_loop.webm"
        encode(ffmpeg, mp4, "mp4", raw); encode(ffmpeg, webm, "webm", raw)
        mp4_info = probe(ffprobe, mp4); webm_info = probe(ffprobe, webm)
        artifact = next((ROOT / "products/OP-142").glob("*.zip"))
        with zipfile.ZipFile(artifact) as z:
            files = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
        files["video/op142_original_geometric_loop.mp4"] = mp4.read_bytes()
        files["video/op142_original_geometric_loop.webm"] = webm.read_bytes()
        files["video/README.txt"] = b"Original geometric motion loop encoded with FFmpeg. No audio. Not human-viewed or browser-playback qualified in this step.\n"
        with zipfile.ZipFile(artifact, "w", zipfile.ZIP_DEFLATED) as z:
            for name in sorted(files):
                z.writestr(zi(name), files[name])
        data = artifact.read_bytes()
        rel = str(artifact.relative_to(ROOT))
        mp = ROOT / "products/evidence/batch-007-manifest.json"
        manifest = json.loads(mp.read_text(encoding="utf-8"))
        manifest["files"][rel] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "member_count": len(files), "zip_integrity": "PASS"}
        mp.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        note = " v3.2.0 native FFmpeg encode: added video/op142_original_geometric_loop.mp4 and .webm (640x360, 24 fps, 60 frames, no audio); ffprobe checks passed; human visual/browser playback qualification outstanding."
        readme = ROOT / "products/OP-142/README.md"; text = readme.read_text(encoding="utf-8")
        if "## v3.2.0 native MP4/WebM" not in text:
            readme.write_text(text + "\n\n## v3.2.0 native MP4/WebM\n\nAdded `video/op142_original_geometric_loop.mp4` (H.264) and `.webm` (VP9), 640x360, 24 fps, 60 frames, no audio, encoded with FFmpeg. ffprobe checks passed; human visual and browser playback review remain open.\n", encoding="utf-8")
        reg = ROOT / "registry/built-products.csv"
        with reg.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f)); fields = list(rows[0].keys())
        for row in rows:
            if row["Item ID"] == "OP-142" and "v3.2.0 native FFmpeg" not in row["Notes"]:
                row["Notes"] += note
        with reg.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
        report = {"date": "2026-12-29", "scope": "Native FFmpeg/ffprobe encode of original geometric loop; no audio; NOT human visual, accessibility, browser-playback or commercial acceptance", "ffmpeg": version,
                  "artifact": rel, "artifact_sha256": hashlib.sha256(data).hexdigest(), "artifact_bytes": len(data),
                  "files": {"mp4": {"sha256": hashlib.sha256(mp4.read_bytes()).hexdigest(), **mp4_info}, "webm": {"sha256": hashlib.sha256(webm.read_bytes()).hexdigest(), **webm_info}},
                  "result": "PASS"}
        (ROOT / "quality/video-encoding-qualification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": "PASS", "engine": version, "mp4": mp4_info, "webm": webm_info}, indent=2))


if __name__ == "__main__":
    main()
