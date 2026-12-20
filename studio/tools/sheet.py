#!/usr/bin/env python3
"""
sheet.py — contact sheet (grid of frames) banao taake fight ko aankh se dekh sako:
intro kahan, KO kahan, chehre kate to nahi.

  python3 studio/tools/sheet.py <project> --every 50
  python3 studio/tools/sheet.py <project> --from 140 --to 330 --every 8
  python3 studio/tools/sheet.py <project> --tail 600 --every 6
  python3 studio/tools/sheet.py <project> --file out/LONG.mp4 --every 4
  python3 studio/tools/sheet.py <project> --video studio/projects/<p>/raw.mp4 --from 10 --to 40 --every 1

Output: studio/projects/<project>/sheets/sheet_<name>_<a>-<b>.jpg
"""
import argparse, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--video", help="poora path (project ke bajaye)")
    ap.add_argument("--file", help="project ke andar relative path, e.g. out/LONG.mp4")
    ap.add_argument("--from", dest="a", type=float, default=0)
    ap.add_argument("--to", dest="b", type=float, default=0)
    ap.add_argument("--tail", type=float, default=0, help="aakhri N second")
    ap.add_argument("--every", type=float, default=50, help="har kitne second ek frame")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--w", type=int, default=320, help="har frame ki width")
    a = ap.parse_args()

    pdir = os.path.join(ROOT, "studio", "projects", a.project)
    if a.video:
        vid = a.video
    elif a.file:
        vid = os.path.join(pdir, a.file)
    else:
        vid = os.path.join(pdir, "raw.mp4")
    if not os.path.exists(vid):
        sys.exit(f"video nahi mili: {vid}")

    total = dur(vid)
    a0 = a.a
    b0 = a.b if a.b else total
    if a.tail:
        a0 = max(0, total - a.tail)
        b0 = total
    if b0 <= a0:
        b0 = total

    n = max(1, int((b0 - a0) / a.every))
    cols = a.cols
    rows = math.ceil(n / cols)
    sdir = os.path.join(pdir, "sheets")
    os.makedirs(sdir, exist_ok=True)
    name = os.path.splitext(os.path.basename(vid))[0]
    out = os.path.join(sdir, f"sheet_{name}_{int(a0)}-{int(b0)}.jpg")

    # select frames at interval, label each with its timestamp
    fps_expr = f"fps=1/{a.every}"
    vf = (f"{fps_expr},scale={a.w}:-1,"
          f"drawtext=text='%{{eif\\:{a0}+t*{a.every}\\:d}}s':x=6:y=6:fontsize=20:"
          f"fontcolor=yellow:box=1:boxcolor=black@0.6,"
          f"tile={cols}x{rows}:margin=4:padding=4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(a0), "-to", str(b0),
           "-i", vid, "-vf", vf, "-frames:v", "1", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out):
        # drawtext may be unavailable; retry without labels
        vf2 = f"{fps_expr},scale={a.w}:-1,tile={cols}x{rows}:margin=4:padding=4"
        cmd2 = ["ffmpeg", "-y", "-v", "error", "-ss", str(a0), "-to", str(b0),
                "-i", vid, "-vf", vf2, "-frames:v", "1", out]
        r2 = subprocess.run(cmd2, capture_output=True, text=True)
        if r2.returncode != 0:
            sys.exit("sheet fail:\n" + (r.stderr or r2.stderr)[-800:])
    print(f"  ✓ sheet: {out}  ({n} frames, har {a.every}s)")


if __name__ == "__main__":
    main()
