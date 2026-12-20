#!/usr/bin/env python3
"""
commentary.py — PRO add-on: narration (+SFX) kisi rendered video par chadhao.

  python3 studio/tools/commentary.py <p> timeline            # video ki length + frames sheet
  # -> studio/projects/<p>/commentary.json likho:
  #    [{"at": 9.0, "text": "Undefeated Tyson against Pinklon Thomas."}, ...]
  python3 studio/tools/commentary.py <p> make                # edge-tts (free) voice -> *_PRO.mp4
  python3 studio/tools/commentary.py <p> make --engine elevenlabs   # apni key (config.env)

Qaide: line chhoti (3-10 lafz), har 15-30s ek, sirf jo screen par ho. KO/intro par line nahi.
"""
import argparse, importlib.util, json, os, subprocess, sys
from common import pdir, dur, run

HERE = os.path.dirname(os.path.abspath(__file__))


def have(m):
    return importlib.util.find_spec(m) is not None


def tts(text, out, engine, voice="en-US-GuyNeural"):
    if engine == "elevenlabs":
        helper = os.path.join(HERE, "audio_pro.py")
        if os.path.exists(helper):
            r = run([sys.executable, helper, "say", text, out])
            if r.returncode == 0 and os.path.exists(out):
                return True
    if have("edge_tts"):
        r = run([sys.executable, "-m", "edge_tts", "--voice", voice,
                 "--text", text, "--write-media", out])
        if r.returncode == 0 and os.path.exists(out):
            return True
    return False


def find_video(d):
    outd = os.path.join(d, "out")
    for pref in ("LONG.mp4", "STORY.mp4", "FINAL.mp4", "COMPILE.mp4"):
        p = os.path.join(outd, pref)
        if os.path.exists(p):
            return p
    if os.path.isdir(outd):
        for f in sorted(os.listdir(outd)):
            if f.endswith(".mp4") and "_PRO" not in f:
                return os.path.join(outd, f)
    return None


def cmd_timeline(d, project):
    vid = find_video(d)
    if not vid:
        sys.exit("out/ mein koi video nahi — pehle build karo")
    D = dur(vid)
    print(f"🎬 {os.path.relpath(vid, d)}  —  {D:.0f}s")
    print("   commentary.json: [{\"at\": sec, \"text\": \"...\"}]  (har 15-30s, chhoti line)")
    subprocess.run([sys.executable, os.path.join(HERE, "sheet.py"), project,
                    "--file", os.path.relpath(vid, d), "--every", "20"])


def cmd_make(d, project, engine, sfx, no_voice):
    vid = find_video(d)
    if not vid:
        sys.exit("out/ mein koi video nahi")
    cj = os.path.join(d, "commentary.json")
    if not os.path.exists(cj) and not sfx:
        sys.exit("commentary.json nahi — pehle 'timeline' chalao aur likho")
    lines = json.load(open(cj)) if os.path.exists(cj) else []
    tmp = os.path.join(d, ".vo"); os.makedirs(tmp, exist_ok=True)

    inputs = ["-i", vid]
    filt = ["[0:a]aresample=48000,volume=1.0[base]"]
    mix = ["[base]"]
    idx = 1
    if not no_voice:
        for i, ln in enumerate(lines):
            vo = os.path.join(tmp, f"v{i}.mp3")
            if not tts(ln["text"], vo, engine):
                print("  ! voice engine nahi mila (edge-tts install karo ya --engine elevenlabs)")
                break
            inputs += ["-i", vo]
            ms = int(float(ln["at"]) * 1000)
            filt.append(f"[{idx}:a]aresample=48000,volume=1.9,adelay={ms}|{ms}[v{i}]")
            # duck base a little around each line handled globally below
            mix.append(f"[v{i}]")
            idx += 1
    n = len(mix)
    if n == 1:
        print("kuch add nahi hua"); return
    filt.append("".join(mix) + f"amix=inputs={n}:duration=first:normalize=0:dropout_transition=0,alimiter=limit=0.95[ao]")
    out = os.path.join(d, "out", os.path.splitext(os.path.basename(vid))[0] + "_PRO.mp4")
    r = run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filt),
             "-map", "0:v", "-map", "[ao]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out])
    if r.returncode:
        sys.exit("mix fail:\n" + r.stderr[-600:])
    print(f"✓ DONE  {out}  ({dur(out):.0f}s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("action", choices=["timeline", "make"])
    ap.add_argument("--engine", default="edge", choices=["edge", "elevenlabs"])
    ap.add_argument("--sfx", action="store_true")
    ap.add_argument("--no-voice", action="store_true")
    a = ap.parse_args()
    d = pdir(a.project)
    if a.action == "timeline":
        cmd_timeline(d, a.project)
    else:
        cmd_make(d, a.project, a.engine, a.sfx, a.no_voice)


if __name__ == "__main__":
    main()
