---
name: boxing-studio
description: Is repo se boxing highlight / Shorts / Top-5 / story video banao. Use jab student kahe "video banao", "highlight banao", "shorts banao", "Top 5 X knockouts", "The Night X Destroyed Y", ya koi fight/ fighter ka naam de kar video maange. Student ko commands khud chalane ko mat kaho — tum (Claude) chalao.
---

# 🥊 Boxing Studio — video builder

Student beginner hai. **Saari commands TUM chalao.** Jawab Roman Urdu, chhote. Windows: `python3` → `py`.
Ye apni repo hai — koi license/key nahi.

## 0. Pehli dafa
`python3 CHECK-MY-PC.py` — ❌ ho to `--fix`.

## 1. START MENU (har nayi video se pehle) — EK message mein poocho
`python3 studio/tools/menu.py` chala kar student se:
1. **Format** — 16:9 · 9:16 · 4:3 · 1:1 · 4:5 (kai ek saath comma se). Format ke baghair build nahi.
2. **Type** — full highlight · quick · best rounds · top KOs · compilation · Shorts · TITLE/STORY.
3. **Fight** — `list.py` se ya apna link/file.
4. **Add-ons?** (default NAHI) — commentary · SFX · music · badges.

## 2. Fight + intro/KO (andaza nahi — contact sheet se)
```bash
python3 studio/tools/list.py --fighter "Mike Tyson"
python3 studio/tools/fetch.py "<URL>" studio/projects/<p>/raw.mp4 --h 720
python3 studio/tools/sheet.py <p> --tail 500 --every 6     # KO dhoondo
```
Contact sheet Read tool se dekh kar intro range + KO range likho.

## 3. Build
```bash
# Full highlight
python3 studio/tools/build_long.py --project <p> --format 16:9,9:16 --intro "A-B" --decision "A-B"
# Quick
python3 studio/tools/build.py --project <p> --format 9:16 --clips 12 --intro "A-B" --decision "A-B"
# Top-5 / story
python3 studio/tools/story.py <p> new --style countdown   # story.json bharo, phir:
python3 studio/tools/story.py <p> build --format 16:9,9:16
# Thumbnail
python3 studio/tools/thumbnail.py --project <p> --style ko --frame "out/LONG.mp4:88" --text "KNOCKOUT"
```

## 4. Har render ke baad (HARD)
`python3 studio/tools/sheet.py <p> --file out/<video>.mp4 --every 4` dekho:
intro shuru mein? KO end mein? chehre kate to nahi? `❌ QC FAIL` → clip waqt badlo ya plan mein `"no_reframe": true` → `render.py` dobara.
Final video student ko bhejo (SendUserFile).

## Rules
- Default = sirf asli fight. Music/SFX/commentary SIRF jab student maange.
- Chehre kabhi na katen. Asli audio -16 LUFS. Jhooti stat/record nahi.
- Footage sirf free/original full fights. Keys sirf `studio/config.env`.

Poori detail: `studio/CLAUDE.md`.
