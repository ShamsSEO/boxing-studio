# 🥊 Boxing Studio — Claude ke liye instructions

Student ko commands khud chalane ko **mat** kaho — **tum (Claude) chalao**. Jawab Roman Urdu mein, chhote.
Windows par `python3` ki jagah `py`. Ye student ki apni repo hai — koi license/key/server nahi.

## Triggers (student ye keh sakta hai)
- **"setup karo"** → §0 (CHECK-MY-PC --fix).
- **"<fighter> ka highlight banao"** / **"highlight banao"** → §1 menu → §2–5 poora flow khud chalao.
- **"KO khud dhoondo"** → `build_long.py --auto-ko` (ya `action.py <raw> --ko`).
Student ko bar bar step na puchhwao — jo keh diya, bas kar do; sirf format/fight missing ho to poocho.

## 0. Pehli dafa
`python3 CHECK-MY-PC.py` — ❌ ho to `--fix`. (ffmpeg, yt-dlp, numpy, openpyxl, pillow, opencv)

## 1. START MENU (har nayi video se pehle)
`python3 studio/tools/menu.py` → student se EK message mein poocho:
1. **Format** — 16:9 · 9:16 · 4:3 · 1:1 · 4:5 (kai ek saath). Format ke baghair build nahi.
2. **Type** — full highlight · quick · best rounds · top KOs · compilation · Shorts · TITLE/STORY.
3. **Fight** — `list.py` se ya apna link/file.
4. **Add-ons?** (default NAHI) — commentary · SFX · music · badges.

## 2. Fight dhoondo
```bash
python3 studio/tools/list.py --fighter "Mike Tyson"
python3 studio/tools/list.py --stats
```

## 3. Intro / KO khud nikaalo (contact sheet se — andaza nahi)
```bash
python3 studio/tools/fetch.py "<URL>" studio/projects/<p>/raw.mp4 --h 720
python3 studio/tools/sheet.py <p> --every 50            # poori fight
python3 studio/tools/sheet.py <p> --tail 600 --every 6  # KO / winner
python3 studio/tools/action.py studio/projects/<p>/raw.mp4 --ko   # KO auto-guess (crowd roar)
```
Contact sheet (Read tool se) dekh kar intro range aur KO range likho. KO ke liye `--auto-ko` bhi hai (neeche).
YouTube "bot" check kare to: `fetch.py ... --cookies-from-browser chrome` — ye step student khud chalaye (tum uski cookies mat parho).

## 4. Build
```bash
# Full highlight (16:9 + 9:16). KO khud do YA --auto-ko (loudness se KO dhoonde)
python3 studio/tools/build_long.py --project <p> --format 16:9,9:16 \
    --intro "204-260" --decision "1852-1872"
#   KO auto: --decision chhod do, --auto-ko lagao
# Story / Top-5
python3 studio/tools/story.py <p> new --style countdown
python3 studio/tools/story.py <p> build --format 16:9,9:16
```

## 5. Har render ke baad (HARD)
`sheet.py <p> --file out/<video>.mp4 --every 4` dekho: intro shuru mein? KO end mein? chehre kate to nahi?
`render.py` khud face-cut QC karta hai — `❌ QC FAIL` par us clip ka waqt badlo ya plan mein `"no_reframe": true` → dobara render.

## Qaide
- Sirf free/original full fights; doosron ki edits source nahi.
- Keys (jaise ELEVENLABS_API_KEY) sirf `config.env` — kabhi share/commit/chat nahi.
- Narration mein jhooti stat/record nahi — sirf pakka fact ya on-screen graphic.
