#!/usr/bin/env python3
"""
action.py — "zor ka action" lamhe andaza karo (audio loudness + scene activity).
Crowd roar + tez cuts aksar knockdown/KO ke paas hote hain. Pakka KO aankh se sheet.py se dekho.

  python3 studio/tools/action.py studio/projects/<p>/raw.mp4 --top 10
"""
import argparse, re, subprocess


def loud_peaks(video, win=5):
    # RMS level per short window via astats (approx): use ebur128 momentary loudness
    cmd = ["ffmpeg", "-i", video, "-af", "ebur128=metadata=1", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    peaks = []
    t = 0.0
    for m in re.finditer(r"t:\s*([0-9.]+)\s+.*?M:\s*(-?[0-9.]+)", r.stderr):
        peaks.append((float(m.group(1)), float(m.group(2))))
    return peaks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--top", type=int, default=10)
    a = ap.parse_args()
    peaks = loud_peaks(a.video)
    if not peaks:
        print("audio analyse nahi hua"); return
    peaks.sort(key=lambda x: x[1], reverse=True)
    picked, used = [], []
    for t, lv in peaks:
        if all(abs(t - u) > 15 for u in used):  # spread out
            picked.append((t, lv)); used.append(t)
        if len(picked) >= a.top:
            break
    picked.sort()
    print("🔊 sab se loud lamhe (crowd roar ~ action/KO). sheet.py se pakka karo:")
    for t, lv in picked:
        print(f"   {int(t//60)}:{int(t%60):02d}  ({t:.0f}s)  loudness {lv:.1f}")


if __name__ == "__main__":
    main()
