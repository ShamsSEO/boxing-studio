# 🥊 Boxing Studio

Apna **faceless boxing-highlights** tool — YouTube se asli full fights le kar khud-ba-khud
highlight / Shorts / Top-5 / story videos banata hai. **Apna code, apna data, koi key/license nahi.**
Kisi bhi PC par clone karo aur chalao.

> Workflow inspired by *Boxing Highlights Studio*. Footage sirf free/original full-fight uploads se;
> doosre channel ki edits kabhi source nahi.

## Library
- **9,911 full fights** (1921–2026, 69 channels) — `studio/data/fights.csv`
- **16,449 fighter-wise entries** — `studio/data/fighters.csv`

## Pehli dafa (setup)
```bash
python3 CHECK-MY-PC.py --fix      # ffmpeg, yt-dlp, numpy, openpyxl, pillow, opencv
```

## Kaise chalaye
```bash
# 0) Menu dekho
python3 studio/tools/menu.py

# 1) Fight dhoondo
python3 studio/tools/list.py --fighter "Mike Tyson"
python3 studio/tools/list.py --stats

# 2) Full highlight (intro -> spaced clips -> KO), 16:9 + 9:16 ek saath
python3 studio/tools/build_long.py --project tyson-spinks --url "<YouTube URL>" \
    --format 16:9,9:16 --intro "20-70" --decision "<KO s>-<KO e>"

# 3) Contact sheet se check karo (chehre, KO end par)
python3 studio/tools/sheet.py tyson-spinks --file out/LONG.mp4 --every 4

# 4) Thumbnail
python3 studio/tools/thumbnail.py --project tyson-spinks --style ko --frame "out/LONG.mp4:88" --text "KNOCKOUT"

# 5) Story / Top-5 video
python3 studio/tools/story.py tyson-kos new --style countdown
#   studio/projects/tyson-kos/story.json bharo (url, label, ko[s,e], vo), phir:
python3 studio/tools/story.py tyson-kos build --format 16:9,9:16
```

## Tools
| tool | kaam |
|---|---|
| `list.py` | library search (fighter / channel / year) |
| `fetch.py` | YouTube full fight download (yt-dlp, `--cookies-from-browser`) |
| `sheet.py` | contact sheet (QC: intro/KO/chehre dekhna) |
| `build_long.py` | highlight ka plan (intro → clips → KO) |
| `render.py` | reframe (chehre na katen) + concat + loudnorm + face-cut QC |
| `story.py` | Title/Story video (cards + narration + slow-mo replay) |
| `thumbnail.py` | 1280×720 thumbnail (5 styles) |
| `menu.py` | START MENU |

## Formats
`16:9` YouTube · `9:16` Shorts/Reels/TikTok · `4:3` · `1:1` · `4:5` (kai ek saath comma se).

## Rules
- Sirf free/original full fights. Doosron ki edited videos source nahi.
- Koi API key / token repo mein nahi (`config.env` gitignored).
- Downloads/renders (`studio/projects/`, `*.mp4`) commit nahi hote.
