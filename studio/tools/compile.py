#!/usr/bin/env python3
"""
compile.py — kai fights ke KO ek video mein (compilation / countdown).

  # apne links + KO ka waqt (@start-end seconds):
  python3 studio/tools/compile.py --project best-kos \
      --urls "URL1@1520-1531,URL2@600-612" --format 9:16

  # fighter ke top KOs library se (waqt khud nahi aata -> har clip sheet.py se check karo):
  python3 studio/tools/compile.py --project tyson-kos --fighter "Mike Tyson" --n 8 --format 16:9 --style countdown

--style: plain | countdown (#N label har clip par)
NOTE: library se auto KO waqt pakka nahi hota -- har clip ko sheet.py se dekh kar @s-e do.
"""
import argparse, csv, os, subprocess, sys
from common import ROOT, DATA, pdir, FORMATS, suffix, run, dur
try:
    from persons import center_x, crop_box_for_face
except Exception:
    def center_x(v, t): return 0.5
    def crop_box_for_face(iw, ih, ow, oh, cx):
        s = max(ow/iw, oh/ih); sw, sh = round(iw*s), round(ih*s)
        return sw, sh, int(min(sw-ow, max(0, cx*sw-ow/2))), int(max(0, (sh-oh)/2))

HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont
FONTS = ["/System/Library/Fonts/Supplemental/Impact.ttf",
         "/System/Library/Fonts/Supplemental/Arial Black.ttf"]


def font(sz):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def label_png(path, ow, oh, text):
    img = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(int(oh * 0.18))
    d.text((40 + 3, 30 + 3), text, font=f, fill=(0, 0, 0, 200))
    d.text((40, 30), text, font=f, fill=(230, 40, 40, 255))
    img.save(path)


def grab_wh(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", path])
    w, h = r.stdout.strip().split("x")
    return int(w), int(h)


def parse_urls(s):
    out = []
    for part in s.split(","):
        part = part.strip()
        if "@" in part:
            u, se = part.rsplit("@", 1)
            a, b = se.split("-")
            out.append((u, float(a), float(b)))
        else:
            out.append((part, None, None))
    return out


def from_library(fighter, n):
    path = os.path.join(DATA, "fights.csv")
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8"))
            if fighter.lower() in (r.get("Title", "") or "").lower()]
    picks = []
    for r in rows[:n]:
        picks.append((r["URL"], None, None, r.get("Title", "")))
    return picks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--urls")
    ap.add_argument("--fighter")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--format", default="16:9")
    ap.add_argument("--style", default="plain", choices=["plain", "countdown"])
    ap.add_argument("--clip", type=float, default=11.0, help="KO clip length if no @s-e")
    a = ap.parse_args()

    d = pdir(a.project)
    srcdir = os.path.join(d, "fights"); os.makedirs(srcdir, exist_ok=True)

    items = []
    if a.urls:
        for u, s, e in parse_urls(a.urls):
            items.append([u, s, e, ""])
    elif a.fighter:
        items = [list(x) for x in from_library(a.fighter, a.n)]
    else:
        sys.exit("--urls ya --fighter do")

    for fmt in [f.strip() for f in a.format.split(",")]:
        ow, oh = FORMATS[fmt]
        sfx = suffix(fmt)
        clips = []
        total = len(items)
        for i, (u, s, e, title) in enumerate(items):
            f = os.path.join(srcdir, f"f{i:02d}.mp4")
            if not os.path.exists(f) and u:
                print(f"⬇️  {i+1}/{total}")
                run([sys.executable, os.path.join(HERE, "fetch.py"), u, f])
            if not os.path.exists(f):
                print("  ! skip:", u); continue
            if s is None:
                D = dur(f)
                s = max(0, D - a.clip); e = D  # auto: last part (CHECK with sheet.py!)
            iw, ih = grab_wh(f)
            cx = center_x(f, (s + e) / 2)
            sw, sh, cxp, cyp = crop_box_for_face(iw, ih, ow, oh, cx)
            vf = f"scale={sw}:{sh},crop={ow}:{oh}:{cxp}:{cyp},setsar=1,fps=30,format=yuv420p"
            out = os.path.join(d, f".c{i:02d}{sfx}.mp4")
            run(["ffmpeg", "-y", "-v", "error", "-ss", str(s), "-to", str(e), "-i", f,
                 "-vf", vf, "-af", "aresample=48000", "-c:v", "libx264", "-preset", "veryfast",
                 "-crf", "20", "-c:a", "aac", "-b:a", "160k", out])
            if a.style == "countdown":
                num = total - i
                png = os.path.join(d, f".n{i:02d}.png")
                label_png(png, ow, oh, f"#{num}")
                out2 = os.path.join(d, f".cc{i:02d}{sfx}.mp4")
                run(["ffmpeg", "-y", "-v", "error", "-i", out, "-i", png,
                     "-filter_complex", "[0:v][1:v]overlay=0:0:enable='lte(t,2.5)'[v]",
                     "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast",
                     "-crf", "20", "-c:a", "aac", "-b:a", "160k", out2])
                out = out2 if os.path.exists(out2) else out
            if os.path.exists(out):
                clips.append(out)

        if not clips:
            print("koi clip nahi bana"); continue
        ins = []
        for c in clips:
            ins += ["-i", c]
        n = len(clips)
        fc = ""
        for j in range(n):
            fc += f"[{j}:v]fps=30,scale={ow}:{oh},setsar=1[v{j}];[{j}:a]aresample=48000[a{j}];"
        fc += "".join(f"[v{j}][a{j}]" for j in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        outp = os.path.join(d, "out", f"COMPILE{sfx}.mp4")
        os.makedirs(os.path.dirname(outp), exist_ok=True)
        r = run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", fc,
                 "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
                 "-crf", "20", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                 "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", outp])
        if r.returncode:
            print("concat fail:", r.stderr[-400:]); continue
        print(f"✓ DONE  {outp}  ({dur(outp):.0f}s)")
        if not a.urls:
            print("  ⚠ library se waqt auto hai — har clip sheet.py se check karo, ghalat ho to --urls @s-e do")


if __name__ == "__main__":
    main()
