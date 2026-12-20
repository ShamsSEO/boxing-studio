#!/usr/bin/env python3
"""
build.py — QUICK highlight (chhoti, tez). Beginner-friendly.
Intro -> ~12 chhote clips -> KO/decision. build_long.py ka halka version.

  python3 studio/tools/build.py --project <p> --url "<URL>" --format 9:16 \
      --clips 12 --intro "252-260" --decision "1852-1866"
"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--url")
    ap.add_argument("--source", default="raw.mp4")
    ap.add_argument("--format", default="9:16")
    ap.add_argument("--clips", type=int, default=12)
    ap.add_argument("--intro")
    ap.add_argument("--decision")
    ap.add_argument("--end", type=float)
    ap.add_argument("--mute", action="store_true")
    a = ap.parse_args()

    # quick = fewer, slightly shorter clips, 'crop-skip' rhythm
    cmd = [sys.executable, os.path.join(HERE, "build_long.py"),
           "--project", a.project, "--format", a.format,
           "--structure", "crop-skip", "--clips", str(a.clips),
           "--clip-len", "2.6", "--source", a.source]
    if a.url:
        cmd += ["--url", a.url]
    if a.intro:
        cmd += ["--intro", a.intro]
    if a.decision:
        cmd += ["--decision", a.decision]
    if a.end:
        cmd += ["--end", str(a.end)]
    if a.mute:
        cmd += ["--mute"]
    sys.exit(subprocess.run(cmd).returncode)


if __name__ == "__main__":
    main()
