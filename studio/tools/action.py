#!/usr/bin/env python3
"""
action.py — "zor ka action" lamhe (audio loudness se). Crowd roar + tez cuts
aksar knockdown/KO ke paas hote hain.

  python3 studio/tools/action.py studio/projects/<p>/raw.mp4 --top 10   # loud lamhe
  python3 studio/tools/action.py studio/projects/<p>/raw.mp4 --ko       # auto KO window -> "s-e"
  python3 studio/tools/action.py studio/projects/<p>/raw.mp4 --ko --pre 18 --post 12

--ko: sab se zyada *sustained* crowd-roar (aksar asli KO) ke aas-paas ka window
deta hai, aur "KO_RANGE: s-e" chhaapta hai (build_long.py --auto-ko ise parse karta hai).
Pakka KO phir bhi sheet.py se aankh se dekho — ye andaza hai.
"""
import argparse, re, subprocess, sys

SILENCE = -70.0  # LUFS se neeche = khamoshi (gate)


def loudness_series(video):
    """Return time-sorted [(t_sec, momentary_LUFS)], silence gated out.

    ebur128 ki momentary loudness frame-metadata (lavfi.r128.M) se padhte hain —
    ye har ffmpeg build par chalta hai (purane t:/M: stderr lines par nahi).
    """
    cmd = ["ffmpeg", "-nostats", "-hide_banner", "-i", video,
           "-af", "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M",
           "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    text = (r.stdout or "") + "\n" + (r.stderr or "")
    series, t = [], None
    for line in text.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            t = float(m.group(1)); continue
        m = re.search(r"lavfi\.r128\.M=(-?[0-9.]+)", line)
        if m and t is not None:
            lv = float(m.group(1))
            if lv > SILENCE:
                series.append((t, lv))
    return series


def smoothed(series, win=3.0):
    """Rolling-mean loudness over ~win sec (transient click nahi, sustained roar)."""
    n = len(series)
    if n == 0:
        return []
    half = win / 2.0
    out = []
    lo = hi = 0
    ssum = 0.0
    for i in range(n):
        t = series[i][0]
        while hi < n and series[hi][0] <= t + half:
            ssum += series[hi][1]; hi += 1
        while lo < n and series[lo][0] < t - half:
            ssum -= series[lo][1]; lo += 1
        cnt = hi - lo
        out.append((t, ssum / cnt if cnt else series[i][1]))
    return out


def top_moments(series, n, spread=15.0):
    """n loudest moments, kam az kam `spread` sec door."""
    picked, used = [], []
    for t, lv in sorted(series, key=lambda x: x[1], reverse=True):
        if all(abs(t - u) > spread for u in used):
            picked.append((t, lv)); used.append(t)
        if len(picked) >= n:
            break
    picked.sort()
    return picked


def guess_ko(series, pre=18.0, post=12.0):
    """Sab se zyada sustained roar ka waqt dhoondo; uske aas-paas KO window do.

    Finishing punch roar-peak se thoda pehle aata hai, is liye window peak se
    `pre` sec pehle shuru aur `post` sec baad khatam hoti hai.
    """
    sm = smoothed(series, win=3.0)
    if not sm:
        return None
    total = series[-1][0]
    # aakhri 2% (credits/black) chhod do taake woh loud slate na uthaye
    cutoff = total * 0.98
    cand = [(t, lv) for t, lv in sm if t <= cutoff] or sm
    peak_t, _ = max(cand, key=lambda x: x[1])
    s = max(0.0, peak_t - pre)
    e = min(total, peak_t + post)
    return round(s, 1), round(e, 1), round(peak_t, 1)


def hms(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--ko", action="store_true", help="auto KO window guess -> 'KO_RANGE: s-e'")
    ap.add_argument("--pre", type=float, default=18.0, help="KO window roar-peak se kitne sec pehle shuru")
    ap.add_argument("--post", type=float, default=12.0, help="KO window roar-peak se kitne sec baad khatam")
    a = ap.parse_args()

    series = loudness_series(a.video)
    if not series:
        print("audio analyse nahi hua (koi loudness data nahi mila)")
        sys.exit(1)

    if a.ko:
        g = guess_ko(series, a.pre, a.post)
        if not g:
            print("KO guess nahi bana"); sys.exit(1)
        s, e, pk = g
        # machine-readable line (build_long --auto-ko ise parse karta hai)
        print(f"KO_RANGE: {s:.0f}-{e:.0f}")
        print(f"🥊 auto-KO andaza: {hms(s)}–{hms(e)}  "
              f"(sab se loud roar @ {hms(pk)})  — sheet.py se pakka karo")
        return

    picked = top_moments(series, a.top)
    print("🔊 sab se loud lamhe (crowd roar ~ action/KO). sheet.py se pakka karo:")
    for t, lv in picked:
        print(f"   {hms(t)}  ({t:.0f}s)  loudness {lv:.1f}")


if __name__ == "__main__":
    main()
