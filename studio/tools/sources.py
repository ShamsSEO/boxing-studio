#!/usr/bin/env python3
"""
sources.py — kisi fight ke YouTube sources dhoondo (yt-dlp search) aur classify karo.

  python3 studio/tools/sources.py "Joshua vs Klitschko"

🟢 FULL  (full fight, best)  ·  🔵 OFFICIAL (promotion/official)  ·  🔴 COMP (compilation — kabhi nahi)
"""
import json, subprocess, sys, re

OFFICIAL = re.compile(r"(DAZN|Top Rank|Matchroom|Queensberry|Sky Sports|ESPN|PBC|boxing)", re.I)
COMP = re.compile(r"(highlight|compilation|every punch|top \d+|best of|knockouts?|edit|react)", re.I)
FULL = re.compile(r"(full fight|full match|complete fight|entire fight)", re.I)


def search(q, n=12):
    cmd = ["yt-dlp", f"ytsearch{n}:{q} full fight", "--flat-playlist", "--no-warnings",
           "--print", "%(title)s\t%(channel)s\t%(duration)s\t%(webpage_url)s"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = []
    for ln in r.stdout.splitlines():
        parts = ln.split("\t")
        if len(parts) >= 4:
            out.append(parts)
    return out


def classify(title, dur):
    try:
        d = float(dur)
    except (ValueError, TypeError):
        d = 0
    if COMP.search(title):
        return "🔴 COMP"
    if FULL.search(title) or d > 1500:
        return "🟢 FULL"
    if OFFICIAL.search(title):
        return "🔵 OFFICIAL"
    return "⚪ ?"


def main():
    if len(sys.argv) < 2:
        sys.exit('usage: sources.py "A vs B"')
    q = sys.argv[1]
    rows = search(q)
    if not rows:
        print("kuch nahi mila (yt-dlp network chahiye)"); return
    print(f"🔎 {q}\n")
    for title, ch, dur, url in rows:
        tag = classify(title, dur)
        mm = f"{int(float(dur))//60}:{int(float(dur))%60:02d}" if dur and dur.replace('.','').isdigit() else "?"
        print(f"{tag}  {title[:60]}")
        print(f"      {ch}  |  {mm}  |  {url}")
    print("\n🟢 FULL ya 🔵 OFFICIAL chuno. 🔴 COMP kabhi source nahi.")


if __name__ == "__main__":
    main()
