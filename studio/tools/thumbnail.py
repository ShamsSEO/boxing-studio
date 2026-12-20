#!/usr/bin/env python3
"""
thumbnail.py — 1280x720 YouTube thumbnail banao (chehra kabhi na kate).

  python3 studio/tools/thumbnail.py --list
  python3 studio/tools/thumbnail.py --project <p> --style ko --frame <p>:1866 --text "KNOCKOUT"
  python3 studio/tools/thumbnail.py --project <p> --style hero --frame out/LONG.mp4:120 --text "KNOCKOUT|MACHINE"

Styles: ko · hero · bigword · faceoff(left/right images) · bar
Frame: "<project>:<second>"  ya  "<relative.mp4>:<second>"
"""
import argparse, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
W, H = 1280, 720

STYLES = {
    "ko":      "Red glow + big impact word, bottom. KO moment frame.",
    "hero":    "One fighter big on a side, 2-line word on the other.",
    "bigword": "Full-bleed frame + one huge word across the middle.",
    "faceoff": "Two fighters split with VS. --left/--right images.",
    "bar":     "Bottom red bar + white title.",
    "arrow":   "Red arrow + circle pointing at the action + word.",
    "sticker": "Angled yellow sticker label (corner) + word.",
}

FONTS = ["/System/Library/Fonts/Supplemental/Impact.ttf",
         "/System/Library/Fonts/Supplemental/Arial Black.ttf",
         "/Library/Fonts/Arial Black.ttf"]


def font(sz):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def grab_frame(spec, pdir):
    name, sec = spec.rsplit(":", 1)
    vid = os.path.join(pdir, name) if ("/" in name or name.endswith(".mp4")) \
        else os.path.join(pdir, "raw.mp4")
    if not os.path.exists(vid):
        # name may be a project alias == raw.mp4 already handled
        vid = os.path.join(pdir, name + ".mp4") if os.path.exists(os.path.join(pdir, name + ".mp4")) else vid
    out = os.path.join(pdir, ".thumbframe.jpg")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", sec, "-i", vid,
                    "-frames:v", "1", out], check=False)
    if not os.path.exists(out):
        sys.exit(f"frame grab fail from {vid} @ {sec}s")
    return out


def cover(img):
    iw, ih = img.size
    s = max(W / iw, H / ih)
    img = img.resize((round(iw * s), round(ih * s)))
    x = (img.width - W) // 2
    y = (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def outline_text(d, xy, text, fnt, fill=(255, 255, 255), ow=6, oc=(0, 0, 0)):
    x, y = xy
    for dx in range(-ow, ow + 1, 2):
        for dy in range(-ow, ow + 1, 2):
            d.text((x + dx, y + dy), text, font=fnt, fill=oc)
    d.text((x, y), text, font=fnt, fill=fill)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--project")
    ap.add_argument("--style", default="ko", choices=list(STYLES))
    ap.add_argument("--frame", help="<name>:<second>")
    ap.add_argument("--text", default="", help="word(s), '|' se nayi line")
    ap.add_argument("--left"); ap.add_argument("--right")
    ap.add_argument("--out")
    a = ap.parse_args()

    if a.list:
        print("Thumbnail styles:")
        for k, v in STYLES.items():
            print(f"  {k:8} — {v}")
        return
    if not a.project:
        sys.exit("--project do")
    pdir = os.path.join(ROOT, "studio", "projects", a.project)

    if a.style == "faceoff":
        base = Image.new("RGB", (W, H), (10, 10, 12))
        for img_path, x0 in [(a.left, 0), (a.right, W // 2)]:
            if img_path and os.path.exists(img_path):
                im = cover(Image.open(img_path).convert("RGB")).crop((0, 0, W // 2, H))
                base.paste(im, (x0, 0))
        d = ImageDraw.Draw(base)
        outline_text(d, (W // 2 - 70, H // 2 - 70), "VS", font(140), (230, 40, 40))
    else:
        frame = grab_frame(a.frame, pdir) if a.frame else None
        base = cover(Image.open(frame).convert("RGB")) if frame else Image.new("RGB", (W, H), (20, 20, 20))
        d = ImageDraw.Draw(base)
        lines = [t for t in a.text.split("|") if t]
        if a.style == "ko":
            glow = Image.new("RGB", (W, H), (200, 20, 20))
            base = Image.blend(base, glow, 0.18)
            d = ImageDraw.Draw(base)
            y = H - 180
            for ln in lines:
                outline_text(d, (50, y), ln.upper(), font(120), (255, 230, 40))
                y += 120
        elif a.style == "hero":
            y = 120
            for ln in lines:
                outline_text(d, (60, y), ln.upper(), font(110))
                y += 110
        elif a.style == "bigword":
            if lines:
                f = font(180)
                tw = d.textbbox((0, 0), lines[0].upper(), font=f)[2]
                outline_text(d, ((W - tw) // 2, H // 2 - 90), lines[0].upper(), f, (255, 255, 255), 8)
        elif a.style == "bar":
            d.rectangle([0, H - 150, W, H], fill=(200, 25, 25))
            if lines:
                outline_text(d, (40, H - 135), lines[0].upper(), font(96), (255, 255, 255), 3)
        elif a.style == "arrow":
            # red circle + arrow pointing to center-right action
            cx, cy = int(W * 0.62), int(H * 0.42)
            d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], outline=(230, 30, 30), width=10)
            d.line([(cx - 320, cy - 200), (cx - 95, cy - 70)], fill=(230, 30, 30), width=16)
            d.polygon([(cx - 95, cy - 70), (cx - 150, cy - 70), (cx - 120, cy - 120)], fill=(230, 30, 30))
            if lines:
                outline_text(d, (50, H - 150), lines[0].upper(), font(100), (255, 230, 40), 6)
        elif a.style == "sticker":
            # angled yellow sticker top-left
            st = Image.new("RGBA", (520, 150), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rectangle([0, 0, 520, 150], fill=(245, 205, 30, 255))
            lbl = (lines[0].upper() if lines else "KO")
            f = font(90); bb = sd.textbbox((0, 0), lbl, font=f)
            sd.text((260 - (bb[2]-bb[0])//2, 75 - (bb[3]-bb[1])//2 - bb[1]), lbl, font=f, fill=(20, 20, 20, 255))
            st = st.rotate(-8, expand=True)
            base.paste(st, (40, 50), st)
            if len(lines) > 1:
                outline_text(d, (50, H - 150), lines[1].upper(), font(96), (255, 255, 255), 5)

    out = a.out or os.path.join(pdir, f"thumb_{a.style}.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    base.save(out, quality=92)
    print(f"✓ DONE  {out}")


if __name__ == "__main__":
    main()
