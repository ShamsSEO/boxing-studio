#!/usr/bin/env python3
"""
scene.py — scene-change timestamps nikaalo (ffmpeg scene detection).
build_long/action in ko "jump" points ke liye use kar sakte hain.

  python3 studio/tools/scene.py studio/projects/<p>/raw.mp4 --threshold 0.4
"""
import argparse, re, subprocess, sys


def scenes(video, threshold):
    cmd = ["ffmpeg", "-i", video, "-filter_complex",
           f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    ts = []
    for m in re.finditer(r"pts_time:([0-9.]+)", r.stderr):
        ts.append(round(float(m.group(1)), 2))
    return ts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--threshold", type=float, default=0.4)
    a = ap.parse_args()
    ts = scenes(a.video, a.threshold)
    print(f"{len(ts)} scene cuts:")
    print(", ".join(str(t) for t in ts[:200]))


if __name__ == "__main__":
    main()
