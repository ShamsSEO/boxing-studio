#!/usr/bin/env python3
"""
fetch.py — ek YouTube full fight download karo (yt-dlp).

  python3 studio/tools/fetch.py "<URL>" studio/projects/<p>/raw.mp4
  python3 studio/tools/fetch.py "<URL>" studio/projects/<p>/raw.mp4 --h 720
  python3 studio/tools/fetch.py "<URL>" --check          # sirf verify (download nahi)
  python3 studio/tools/fetch.py "<URL>" out.mp4 --cookies-from-browser chrome

- YouTube kabhi "Sign in to confirm you're not a bot" maangta hai -> browser cookies chahiye.
  Default: khud chrome/safari/firefox try karta hai. Apna browser --cookies-from-browser se do.
- Sirf tumhari apni / free full-fight uploads. Doosre channel ki edited video source nahi.
"""
import argparse, os, subprocess, sys

BROWSERS = ["chrome", "safari", "brave", "edge", "firefox"]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def cookie_args(pref=None):
    """Return a list of candidate cookie-arg lists to try, in order."""
    cands = [[]]  # first try with no cookies
    order = ([pref] if pref else []) + BROWSERS
    for b in order:
        cands.append(["--cookies-from-browser", b])
    return cands


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out", nargs="?", help="output mp4 path")
    ap.add_argument("--h", type=int, default=720, help="max height (480/720/1080)")
    ap.add_argument("--check", action="store_true", help="sirf URL verify karo")
    ap.add_argument("--cookies-from-browser", dest="browser", help="chrome/safari/firefox…")
    a = ap.parse_args()

    if not a.url.startswith("http"):
        # ytsearch fallback (naam diya ho to)
        a.url = f"ytsearch1:{a.url}"

    cands = cookie_args(a.browser)

    if a.check:
        for ck in cands:
            r = run(["yt-dlp", "--simulate", "--no-warnings"] + ck +
                    ["--print", "%(title)s | %(duration>%H:%M:%S)s | %(channel)s", a.url])
            if r.returncode == 0:
                via = f"  (via {ck[1]} cookies)" if ck else ""
                print("✅", r.stdout.strip() + via)
                return
            last = r.stderr.strip()[:200]
        print("❌ reachable nahi:", last)
        sys.exit(1)

    if not a.out:
        sys.exit("output path do, e.g. studio/projects/myfight/raw.mp4")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)

    fmt = f"bv*[height<={a.h}][ext=mp4]+ba[ext=m4a]/b[height<={a.h}]/best"
    print(f"⬇️  downloading -> {a.out} (max {a.h}p)…")
    for ck in cands:
        cmd = ["yt-dlp", "-f", fmt, "--merge-output-format", "mp4",
               "-o", a.out, "--no-playlist", "--no-warnings"] + ck + [a.url]
        r = subprocess.run(cmd)
        if r.returncode == 0 and os.path.exists(a.out):
            mb = os.path.getsize(a.out) / 1e6
            via = f" (via {ck[1]} cookies)" if ck else ""
            print(f"✓ DONE  {a.out}  ({mb:.0f} MB){via}")
            return
    sys.exit("❌ download fail — URL/format check karo, ya apna browser --cookies-from-browser se do")


if __name__ == "__main__":
    main()
