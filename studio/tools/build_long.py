#!/usr/bin/env python3
"""
build_long.py — full-fight highlight ka plan banao aur render karo.
Intro se shuru -> chhote spaced action clips -> KO/decision end par (lazmi).

  python3 studio/tools/build_long.py --project ali-foreman --url "<URL>" \
      --format 16:9 --structure best-parts --intro "204-260" --decision "1852-1872" --end 1852

  python3 studio/tools/build_long.py --project ali-foreman --format 16:9,9:16 \
      --intro "204-260" --decision "1852-1872" --clips 26

  # KO khud dhoondo (crowd roar/loudness se) — --decision chhod do:
  python3 studio/tools/build_long.py --project ali-foreman --format 16:9 \
      --intro "204-260" --auto-ko

Structures: best-parts (default) · crop-skip · hook (KO ka 2s teaser pehle)
Formats: 16:9 9:16 4:3 1:1 4:5  (kai ek saath: 16:9,9:16)
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FMT_SUFFIX = {"16:9": "", "9:16": "_9x16", "4:3": "_4x3", "1:1": "_1x1", "4:5": "_4x5"}


def parse_range(s):
    a, b = s.split("-")
    return float(a), float(b)


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def make_segments(total, intro, decision, end, clips, clip_len, structure):
    segs = []
    # HOOK: 2s teaser of the KO before everything
    if structure == "hook" and decision:
        ks, ke = decision
        segs.append({"s": max(0, ke - 2.5), "e": ke, "hook": True})
    # INTRO
    if intro:
        segs.append({"s": intro[0], "e": intro[1], "intro": True})
    # BODY: spaced short clips between intro-end and decision-start
    body_start = intro[1] if intro else total * 0.05
    body_end = (decision[0] if decision else (end or total * 0.95))
    span = body_end - body_start
    if span > clip_len and clips > 0:
        step = span / clips
        for i in range(clips):
            c = body_start + step * (i + 0.5)
            s = max(body_start, c - clip_len / 2)
            e = min(body_end, s + clip_len)
            if structure == "crop-skip":
                e = min(body_end, s + clip_len * 0.8)  # tighter, more jumps
            segs.append({"s": round(s, 2), "e": round(e, 2)})
    # DECISION / KO (lazmi)
    if decision:
        segs.append({"s": decision[0], "e": decision[1], "decision": True})
    return segs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--url", help="pehle download karo (fetch.py)")
    ap.add_argument("--source", default="raw.mp4")
    ap.add_argument("--format", default="16:9")
    ap.add_argument("--structure", default="best-parts",
                    choices=["best-parts", "crop-skip", "hook"])
    ap.add_argument("--intro", help="announcer intro range, e.g. 204-260")
    ap.add_argument("--decision", help="KO/decision range, e.g. 1852-1872")
    ap.add_argument("--auto-ko", dest="auto_ko", action="store_true",
                    help="KO window khud action.py (loudness) se dhoondo — --decision na do to")
    ap.add_argument("--end", type=float, help="fight khatam (ceremony skip)")
    ap.add_argument("--clips", type=int, default=24)
    ap.add_argument("--clip-len", type=float, default=3.0)
    ap.add_argument("--mute", action="store_true")
    ap.add_argument("--no-reframe", action="store_true")
    ap.add_argument("--template", help="visual look: boost/mirror/zoom/grade/film/speed")
    ap.add_argument("--no-render", action="store_true", help="sirf plan likho")
    a = ap.parse_args()

    pdir = os.path.join(ROOT, "studio", "projects", a.project)
    os.makedirs(pdir, exist_ok=True)
    src = os.path.join(pdir, a.source)

    if a.url and not os.path.exists(src):
        print("⬇️  download…")
        subprocess.run([sys.executable, os.path.join(HERE, "fetch.py"), a.url, src])
    if not os.path.exists(src):
        sys.exit(f"source nahi mila: {src} (--url do ya raw.mp4 rakho)")

    total = dur(src)
    # auto-KO: agar --decision nahi diya aur --auto-ko hai, action.py (loudness) se guess
    if a.auto_ko and not a.decision:
        print("🤖 auto-KO: action.py (crowd roar) se KO dhoond rahe…")
        r = subprocess.run([sys.executable, os.path.join(HERE, "action.py"), src, "--ko"],
                           capture_output=True, text=True)
        m = re.search(r"KO_RANGE:\s*([0-9.]+-[0-9.]+)", (r.stdout or "") + (r.stderr or ""))
        if m:
            a.decision = m.group(1)
            print(f"   -> --decision {a.decision}  (sheet.py se pakka karo)")
        else:
            print("   ! auto-KO fail — --decision khud do. (output:",
                  (r.stdout or r.stderr).strip()[-160:], ")")
    intro = parse_range(a.intro) if a.intro else None
    decision = parse_range(a.decision) if a.decision else None
    clip_len = 2.5 if "9:16" in a.format else a.clip_len
    segs = make_segments(total, intro, decision, a.end, a.clips, clip_len, a.structure)

    made = []
    for fmt in a.format.split(","):
        fmt = fmt.strip()
        suffix = FMT_SUFFIX.get(fmt, "_" + fmt.replace(":", "x"))
        planname = f"plan{suffix}.json" if suffix else "plan.json"
        out = f"out/LONG{suffix}.mp4"
        plan = {"source": a.source, "format": fmt, "out": out,
                "mute": a.mute, "no_reframe": a.no_reframe,
                "template": a.template, "segments": segs}
        json.dump(plan, open(os.path.join(pdir, planname), "w"), indent=2)
        print(f"  plan: {planname}  ({len(segs)} clips, {fmt})")
        made.append(planname)
        if not a.no_render:
            subprocess.run([sys.executable, os.path.join(HERE, "render.py"),
                            a.project, "--plan", planname])
    print("✓ plans:", ", ".join(made))


if __name__ == "__main__":
    main()
