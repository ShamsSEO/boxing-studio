#!/usr/bin/env python3
"""
render.py — ek plan.json ko video mein badlo: har clip kaato, format ke hisaab se
reframe karo (chehre kabhi na katen), jodo, audio normalize, phir face-cut QC.

  python3 studio/tools/render.py <project>
  python3 studio/tools/render.py <project> --plan plan_9x16.json

plan.json shape:
{
  "source": "raw.mp4",            # project ke andar
  "format": "16:9",               # 16:9 | 9:16 | 4:3 | 1:1 | 4:5
  "out": "out/LONG.mp4",
  "mute": false,
  "no_reframe": false,
  "segments": [ {"s": 204.0, "e": 260.0}, {"s": 612, "e": 640}, ... ]
}
"""
import argparse, json, os, subprocess, sys
try:
    import cv2
    HAVE_CV = hasattr(cv2, "CascadeClassifier") and hasattr(cv2, "data")
except Exception:
    HAVE_CV = False


def _cascade():
    try:
        return cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    except Exception:
        return None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

FORMATS = {"16:9": (1280, 720), "9:16": (720, 1280), "4:3": (960, 720),
           "1:1": (720, 720), "4:5": (720, 900)}


def ffprobe_wh(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", path],
                       capture_output=True, text=True)
    w, h = r.stdout.strip().split("x")
    return int(w), int(h)


def face_center_x(video, t, src_w, src_h):
    """Return normalized x (0..1) to center the crop on, using face detection at time t."""
    if not HAVE_CV:
        return 0.5
    cap = cv2.VideoCapture(video)
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return 0.5
    cascade = _cascade()
    if cascade is None:
        return 0.5
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = cascade.detectMultiScale(gray, 1.2, 4, minSize=(40, 40))
    if len(faces) == 0:
        return 0.5
    # center of all faces
    cx = sum((x + w / 2) for (x, y, w, h) in faces) / len(faces)
    return min(1.0, max(0.0, cx / frame.shape[1]))


def reframe_filter(src_w, src_h, ow, oh, cx):
    """Scale to cover, then crop to out size, centered on cx (faces)."""
    scale = max(ow / src_w, oh / src_h)
    sw, sh = round(src_w * scale), round(src_h * scale)
    # crop x so face stays in frame
    max_x = sw - ow
    crop_x = int(min(max_x, max(0, cx * sw - ow / 2)))
    crop_y = int(max(0, (sh - oh) / 2))
    return f"scale={sw}:{sh},crop={ow}:{oh}:{crop_x}:{crop_y}"


def qc_face_cut(out, ow, oh):
    """Flag frames where a big face is cut at the left/right edge."""
    if not HAVE_CV:
        return []
    cascade = _cascade()
    if cascade is None:
        return []
    cap = cv2.VideoCapture(out)
    fails = []
    total = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = int(fps * 3)  # check every ~3s
    i = 0
    while i < total:
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, fr = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        for (x, y, w, h) in cascade.detectMultiScale(g, 1.2, 4, minSize=(60, 60)):
            big = w > ow * 0.14
            at_edge = x <= 2 or (x + w) >= ow - 2
            if big and at_edge:
                fails.append(round(i / fps, 1))
                break
        i += step
    cap.release()
    return fails


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--plan", default="plan.json")
    a = ap.parse_args()

    pdir = os.path.join(ROOT, "studio", "projects", a.project)
    planp = os.path.join(pdir, a.plan)
    if not os.path.exists(planp):
        sys.exit(f"plan nahi mila: {planp}")
    plan = json.load(open(planp))

    src = os.path.join(pdir, plan.get("source", "raw.mp4"))
    if not os.path.exists(src):
        sys.exit(f"source nahi mila: {src}")
    fmt = plan.get("format", "16:9")
    ow, oh = FORMATS[fmt]
    out = os.path.join(pdir, plan.get("out", "out/OUT.mp4"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    src_w, src_h = ffprobe_wh(src)
    segs = plan["segments"]
    mute = plan.get("mute", False)
    no_reframe = plan.get("no_reframe", False)
    template = plan.get("template")  # optional visual look (templates.py)
    look = ""
    if template:
        try:
            from templates import vf as _tvf
            lk = _tvf(template)
            if lk and lk != "null":
                look = "," + lk
        except Exception:
            look = ""

    tmp = os.path.join(pdir, ".cuts")
    os.makedirs(tmp, exist_ok=True)
    parts = []
    print(f"✂️  {len(segs)} clips  →  {fmt} ({ow}x{oh})")
    for i, seg in enumerate(segs):
        s, e = float(seg["s"]), float(seg["e"])
        mid = (s + e) / 2
        cx = 0.5 if no_reframe else face_center_x(src, mid, src_w, src_h)
        vf = f"scale={ow}:{oh}:force_original_aspect_ratio=decrease,pad={ow}:{oh}:-1:-1:black" \
            if no_reframe else reframe_filter(src_w, src_h, ow, oh, cx)
        vf += look + ",setsar=1,fps=30,format=yuv420p"
        part = os.path.join(tmp, f"c{i:03d}.mp4")
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(s), "-to", str(e), "-i", src,
               "-vf", vf]
        if mute:
            cmd += ["-an"]
        else:
            cmd += ["-af", "aresample=48000", "-c:a", "aac", "-b:a", "160k"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", part]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"  ! clip {i} fail:", r.stderr[-300:])
            continue
        parts.append(part)

    # concat
    listf = os.path.join(tmp, "list.txt")
    with open(listf, "w") as fh:
        for p in parts:
            fh.write(f"file '{p}'\n")
    # loudness normalize whole thing
    af = [] if mute else ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11"]
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listf,
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p"] \
        + af + (["-an"] if mute else ["-c:a", "aac", "-b:a", "192k"]) + \
        ["-movflags", "+faststart", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("concat fail:\n" + r.stderr[-800:])

    # QC
    fails = qc_face_cut(out, ow, oh)
    qcp = out.rsplit(".", 1)[0] + ".qc.json"
    json.dump({"fails": fails}, open(qcp, "w"))
    if fails:
        print(f"❌ QC: {len(fails)} jagah bada chehra kinare par kata: {fails[:8]}")
        print("   -> us clip ka waqt badlo ya plan mein \"no_reframe\": true karo.")
    else:
        print("✅ QC PASS — koi chehra nahi kata.")
    print(f"✓ DONE  {out}")


if __name__ == "__main__":
    main()
