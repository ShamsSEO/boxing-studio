#!/usr/bin/env python3
"""
story.py — TITLE / STORY video ("Top 5 X Knockouts", "The Night X Destroyed Y").

  python3 studio/tools/story.py <project> new --style countdown
  # -> studio/projects/<p>/story.json edit karo (url, label, title, vo, ko[s,e])
  python3 studio/tools/story.py <project> build --format 16:9,9:16
  python3 studio/tools/story.py <project> build --no-vo          # bina narration
  python3 studio/tools/story.py <project> build --engine elevenlabs   # apni key (config.env)

story.json:
{
 "style": "countdown",
 "title_card": {"title": "TOP 5 KNOCKOUTS", "sub": "Mike Tyson"},
 "format": "16:9",
 "items": [
   {"url":"<URL>", "label":"#5", "title":"Tyson vs Berbick", "sub":"1986",
    "window":[300,330], "ko":[318,330], "vo":"Number five. Tyson shocks the world.",
    "replay": true}
 ],
 "outro": {"title":"LIKE & SUBSCRIBE"}
}
"""
import argparse, json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FORMATS = {"16:9": (1280, 720), "9:16": (720, 1280), "4:3": (960, 720),
           "1:1": (720, 720), "4:5": (720, 900)}
FMT_SUFFIX = {"16:9": "", "9:16": "_9x16", "4:3": "_4x3", "1:1": "_1x1", "4:5": "_4x5"}
FONTS = ["/System/Library/Fonts/Supplemental/Impact.ttf",
         "/System/Library/Fonts/Supplemental/Arial Black.ttf"]


def font(sz):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def dur(p):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


# ---------- scaffold ----------
def cmd_new(pdir, style):
    os.makedirs(pdir, exist_ok=True)
    sj = os.path.join(pdir, "story.json")
    if os.path.exists(sj):
        print("story.json already hai:", sj); return
    tpl = {"style": style,
           "title_card": {"title": "TOP 5 KNOCKOUTS", "sub": "Fighter Name"},
           "format": "16:9",
           "items": [{"url": "<YouTube URL>", "label": "#5", "title": "A vs B",
                      "sub": "Year", "window": [0, 30], "ko": [20, 30],
                      "vo": "Number five.", "replay": True}],
           "outro": {"title": "LIKE & SUBSCRIBE"}}
    json.dump(tpl, open(sj, "w"), indent=2)
    print("✓ bana:", sj, "\n  isko bharo (url, label, title, window, ko, vo), phir: story.py", os.path.basename(pdir), "build")


# ---------- text card (PIL -> png over black or footage) ----------
def make_card_png(path, ow, oh, title, sub=None, label=None):
    img = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cy = oh // 2
    if label:
        f = font(int(oh * 0.16))
        bb = d.textbbox((0, 0), label, font=f); tw = bb[2] - bb[0]
        d.text(((ow - tw) // 2 + 3, cy - int(oh * 0.23) + 3), label, font=f, fill=(0, 0, 0, 200))
        d.text(((ow - tw) // 2, cy - int(oh * 0.23)), label, font=f, fill=(230, 40, 40, 255))
    f = font(int(oh * 0.085))
    for i, ln in enumerate(title.split("\n")):
        bb = d.textbbox((0, 0), ln, font=f); tw = bb[2] - bb[0]
        y = cy + i * int(oh * 0.1)
        d.text(((ow - tw) // 2 + 3, y + 3), ln, font=f, fill=(0, 0, 0, 210))
        d.text(((ow - tw) // 2, y), ln, font=f, fill=(255, 255, 255, 255))
    if sub:
        f2 = font(int(oh * 0.05))
        bb = d.textbbox((0, 0), sub, font=f2); tw = bb[2] - bb[0]
        d.text(((ow - tw) // 2, cy + int(oh * 0.2)), sub, font=f2, fill=(230, 200, 60, 255))
    img.save(path)


def card_clip(tmp, name, ow, oh, title, sub, label, seconds, bg_src=None, bg_at=0):
    png = os.path.join(tmp, name + ".png")
    make_card_png(png, ow, oh, title, sub, label)
    out = os.path.join(tmp, name + ".mp4")
    sil = ["-f", "lavfi", "-t", str(seconds), "-i", "anullsrc=r=48000:cl=stereo"]
    if bg_src:  # card over blurred footage (silent card audio)
        vf = (f"[0:v]scale={ow}:{oh}:force_original_aspect_ratio=increase,crop={ow}:{oh},"
              f"boxblur=18:2,eq=brightness=-0.15,setsar=1[bg];[bg][1:v]overlay=0:0,fps=30,format=yuv420p[v]")
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(bg_at), "-t", str(seconds), "-i", bg_src,
               "-i", png] + sil + ["-filter_complex", vf, "-map", "[v]", "-map", "2:a",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-c:a", "aac", "-b:a", "160k", "-shortest", out]
    else:  # card over black
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", str(seconds),
               "-i", f"color=c=black:s={ow}x{oh}:r=30", "-i", png] + sil + [
               "-filter_complex", "[0:v][1:v]overlay=0:0,format=yuv420p[v]",
               "-map", "[v]", "-map", "2:a",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-c:a", "aac", "-b:a", "160k", "-shortest", out]
    run(cmd)
    return out


# ---------- narration ----------
def tts(text, out, engine, voice="en-US-GuyNeural"):
    if engine == "elevenlabs":
        # user's own key expected in config.env (ELEVENLABS_API_KEY) — handled by audio helper if present
        helper = os.path.join(HERE, "audio_pro.py")
        if os.path.exists(helper):
            r = run([sys.executable, helper, "say", text, out])
            if r.returncode == 0 and os.path.exists(out):
                return True
    # free edge-tts
    if shutil.which("edge-tts") or _has_mod("edge_tts"):
        r = run([sys.executable, "-m", "edge_tts", "--voice", voice, "--text", text, "--write-media", out])
        if r.returncode == 0 and os.path.exists(out):
            return True
    return False


def _has_mod(m):
    import importlib.util
    return importlib.util.find_spec(m) is not None


# ---------- segment: footage window reframed to format ----------
def clip_segment(tmp, name, src, s, e, ow, oh, slow=1.0):
    out = os.path.join(tmp, name + ".mp4")
    vf = (f"scale={ow}:{oh}:force_original_aspect_ratio=increase,crop={ow}:{oh},setsar=1,fps=30")
    if slow != 1.0:
        vf += f",setpts={slow}*PTS"
    vf += ",format=yuv420p"
    af = f"atempo={1/slow}" if slow != 1.0 else "aresample=48000"
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(s), "-to", str(e), "-i", src,
           "-vf", vf, "-af", af, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-b:a", "160k", out]
    run(cmd)
    return out


def cmd_build(pdir, pname, fmts, engine, no_vo):
    sj = os.path.join(pdir, "story.json")
    if not os.path.exists(sj):
        sys.exit("story.json nahi mila — pehle: story.py " + pname + " new")
    S = json.load(open(sj))
    srcdir = os.path.join(pdir, "src"); os.makedirs(srcdir, exist_ok=True)

    # download each item source once
    for it in S["items"]:
        if it.get("file"):
            it["_src"] = os.path.join(pdir, it["file"]); continue
        vid = os.path.join(srcdir, "s_" + str(abs(hash(it.get("url", ""))) % 10**8) + ".mp4")
        if not os.path.exists(vid) and it.get("url"):
            print("⬇️ ", it.get("title", it["url"]))
            run([sys.executable, os.path.join(HERE, "fetch.py"), it["url"], vid])
        it["_src"] = vid

    for fmt in [f.strip() for f in fmts.split(",")]:
        ow, oh = FORMATS[fmt]
        suffix = FMT_SUFFIX.get(fmt, "_" + fmt.replace(":", "x"))
        tmp = os.path.join(pdir, ".story" + (suffix or "_16x9"))
        shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        parts = []

        # TITLE CARD (over first item footage if available)
        tc = S.get("title_card", {})
        bg = S["items"][0].get("_src") if S["items"] else None
        bg_at = S["items"][0].get("window", [0, 0])[0] if S["items"] else 0
        parts.append(card_clip(tmp, "title", ow, oh, tc.get("title", "TOP KNOCKOUTS"),
                               tc.get("sub"), None, 3.0, bg, bg_at))

        # ITEMS
        for i, it in enumerate(S["items"]):
            src = it.get("_src")
            if not src or not os.path.exists(src):
                print("  ! skip (no source):", it.get("title")); continue
            # label/title card over footage (short)
            parts.append(card_clip(tmp, f"c{i}", ow, oh, it.get("title", ""),
                                   it.get("sub"), it.get("label"), 2.2, src,
                                   it.get("window", [0, 0])[0]))
            # build-up window
            w = it.get("window")
            ko = it.get("ko")
            if w:
                be = (ko[0] if ko else w[1])
                if be - w[0] > 1:
                    seg = clip_segment(tmp, f"b{i}", src, w[0], be, ow, oh)
                    # optional narration over build-up
                    if it.get("vo") and not no_vo:
                        vo = os.path.join(tmp, f"vo{i}.mp3")
                        if tts(it["vo"], vo, engine):
                            seg = mux_vo(tmp, f"bv{i}", seg, vo)
                    parts.append(seg)
            # KO (real audio)
            if ko:
                parts.append(clip_segment(tmp, f"k{i}", src, ko[0], ko[1], ow, oh))
                # slow-mo replay
                if it.get("replay"):
                    parts.append(clip_segment(tmp, f"r{i}", src, ko[0], ko[1], ow, oh, slow=1.8))

        # OUTRO
        if S.get("outro"):
            parts.append(card_clip(tmp, "outro", ow, oh, S["outro"].get("title", "SUBSCRIBE"),
                                   None, None, 2.5))

        # concat (re-encode normalize)
        parts = [p for p in parts if p and os.path.exists(p)]
        n = len(parts)
        ins = []
        for p in parts:
            ins += ["-i", p]
        fc = ""
        for j in range(n):
            fc += f"[{j}:v]fps=30,scale={ow}:{oh},setsar=1[v{j}];[{j}:a]aresample=48000[a{j}];"
        fc += "".join(f"[v{j}][a{j}]" for j in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        out = os.path.join(pdir, "out", f"STORY{suffix}.mp4")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        cmd = ["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", fc,
               "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
               "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
               "-movflags", "+faststart", out]
        r = run(cmd)
        if r.returncode != 0:
            print("  ! concat fail:", r.stderr[-500:]); continue
        print(f"✓ DONE  {out}  ({dur(out):.0f}s)")


def mux_vo(tmp, name, seg, vo):
    """Duck footage under narration, overlay VO."""
    out = os.path.join(tmp, name + ".mp4")
    fc = ("[0:a]aresample=48000,volume=0.35[a0];[1:a]aresample=48000,volume=1.8,adelay=200|200[a1];"
          "[a0][a1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", seg, "-i", vo, "-filter_complex", fc,
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", out]
    run(cmd)
    return out if os.path.exists(out) else seg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("action", choices=["new", "build"])
    ap.add_argument("--style", default="countdown")
    ap.add_argument("--format", default="16:9")
    ap.add_argument("--engine", default="edge", choices=["edge", "elevenlabs"])
    ap.add_argument("--no-vo", action="store_true")
    a = ap.parse_args()
    pdir = os.path.join(ROOT, "studio", "projects", a.project)
    if a.action == "new":
        cmd_new(pdir, a.style)
    else:
        cmd_build(pdir, a.project, a.format, a.engine, a.no_vo)


if __name__ == "__main__":
    main()
