#!/usr/bin/env python3
"""
templates.py — visual "look" templates (copyright-safe edits + style).
render.py in ko use kar sakta hai; standalone bhi apply ho sakta hai:

  python3 studio/tools/templates.py --in a.mp4 --out b.mp4 --template film
  python3 studio/tools/templates.py --list

Templates (ffmpeg video-filter):
  boost   — halki saturation+contrast (default, saaf)
  mirror  — horizontal flip (copyright-safe)
  zoom    — halka punch-in (105%)
  grade   — teal/orange cinematic grade
  film    — warm grade + halka grain + vignette
  speed   — 1.08x (thora tez)
  reframe — kuch nahi (render ka face-reframe chalega)
"""
import argparse, subprocess, sys

TEMPLATES = {
    "boost":  "eq=contrast=1.08:saturation=1.12",
    "mirror": "hflip,eq=contrast=1.06:saturation=1.08",
    "zoom":   "scale=iw*1.05:ih*1.05,crop=iw/1.05:ih/1.05",
    "grade":  "curves=preset=increase_contrast,eq=saturation=1.15,colorbalance=rs=.03:bs=-.03",
    "film":   "eq=contrast=1.05:saturation=1.05:gamma=0.98,noise=alls=6:allf=t,vignette=PI/5",
    "speed":  "setpts=PTS/1.08",
    "reframe": "null",
}


def vf(template):
    return TEMPLATES.get(template, TEMPLATES["boost"])


def apply(src, out, template):
    f = vf(template)
    audio = ["-af", "atempo=1.08"] if template == "speed" else ["-c:a", "copy"]
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f + ",format=yuv420p"] + \
        audio + ["-c:v", "libx264", "-preset", "medium", "-crf", "20", out]
    return subprocess.run(cmd).returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--in", dest="src")
    ap.add_argument("--out")
    ap.add_argument("--template", default="boost", choices=list(TEMPLATES))
    a = ap.parse_args()
    if a.list:
        for k in TEMPLATES:
            print(f"  {k:8} {TEMPLATES[k]}")
        return
    if not (a.src and a.out):
        sys.exit("--in aur --out do (ya --list)")
    sys.exit(apply(a.src, a.out, a.template))


if __name__ == "__main__":
    main()
