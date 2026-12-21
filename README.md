# 🥊 Boxing Studio

Apna **faceless boxing-highlights** studio — YouTube ki asli full fights se khud-ba-khud
**highlight · Shorts · Top-5 · story** videos + thumbnails banata hai.
**Apna code, apna data, koi key / license / server nahi.** Kisi bhi PC par `git clone` karo, chal jaata hai.

> Workflow *Boxing Highlights Studio* se inspired. Footage sirf free / original full-fight
> uploads se — doosre channel ki edited videos kabhi source nahi.

---

## ⚡ Sabse aasan tareeqa — Claude se chalao (commands yaad karne ki zaroorat nahi)

Is folder ko **Claude Code** (ya Claude desktop app → Code) mein kholo aur bas baat karo:

1. **"setup karo"** → Claude `CHECK-MY-PC.py --fix` chala kar saare tools laga deta hai.
2. **"Mike Tyson ka highlight banao — 16:9 aur 9:16"** → Claude fight dhoondta hai, download karta hai,
   KO khud nikaalta hai (`--auto-ko`), video banata hai, QC karta hai, thumbnail bhi.

Claude `CLAUDE.md` follow karta hai aur har step khud chalata hai — tumhe baar baar bata na parega.
(Khud chalana ho to neeche **Manual** commands hain.)

---

## 📚 Library (built-in — `studio/data/`)

| List | Count |
|---|---|
| Saari full fights (1921–2026, 69 channels) | **9,911** + YouTube links → `fights.csv` |
| Fighter-wise | **16,449** entries → `fighters.csv` |

Search: `list.py --fighter "Mike Tyson"` · `--channel "..."` · `--year 1988` · `--stats`

---

## ⚙️ Setup (ek dafa)

```bash
python3 CHECK-MY-PC.py --fix
```

Laata hai: **ffmpeg · yt-dlp · numpy · openpyxl · pillow · opencv** (+ `edge-tts` optional narration).
> yt-dlp aur python libs khud lag jaate hain. **ffmpeg** agar missing ho to script command batati hai —
> Mac: `brew install ffmpeg`, Windows: `winget install ffmpeg`.

---

## ▶️ Manual workflow (agar khud chalana ho)

```bash
# 1) fight dhoondo
python3 studio/tools/list.py --fighter "Mike Tyson"

# 2) download (apne browser ke cookies se — neeche "bot check" dekho)
python3 studio/tools/fetch.py "<URL>" studio/projects/demo/raw.mp4 --h 720 --cookies-from-browser chrome

# 3) intro / KO ka waqt (do tareeqe)
python3 studio/tools/sheet.py demo --tail 500 --every 6            # aankh se contact sheet
python3 studio/tools/action.py studio/projects/demo/raw.mp4 --ko   # KO auto-guess (crowd roar)

# 4) highlight banao (16:9 + 9:16). KO khud do YA --auto-ko lagao
python3 studio/tools/build_long.py --project demo --format 16:9,9:16 --intro "20-70" --auto-ko

# 5) QC — chehre kate to nahi? intro shuru mein, KO end par?
python3 studio/tools/sheet.py demo --file out/LONG.mp4 --every 4

# 6) thumbnail
python3 studio/tools/thumbnail.py --project demo --style ko --frame "out/LONG.mp4:110" --text "KNOCKOUT"

# 7) story / Top-5 video
python3 studio/tools/story.py demo new --style countdown
#    studio/projects/demo/story.json bharo (file/url, label, ko[s,e]), phir:
python3 studio/tools/story.py demo build --format 16:9 --no-vo
```

### 🤖 Auto-KO
`build_long.py --auto-ko` → agar `--decision` na do, to KO window khud **crowd-roar (loudness)** se
dhoondta hai (`action.py --ko` → sabse zyada *sustained* roar). Phir bhi pakka `sheet.py` se dekh lo.

---

## 🧰 Tools (`studio/tools/` — 20)

| tool | kaam |
|---|---|
| `menu.py` | START MENU — Format + Type + Fight + Add-ons poochta hai |
| `list.py` | library search: `--fighter / --channel / --year / --stats` |
| `sources.py` | YouTube par sources dhoondo (`"A vs B"`) — 🟢FULL / 🔵OFFICIAL / 🔴COMP |
| `fetch.py` | full fight download (yt-dlp, `--h`, `--cookies-from-browser`) |
| `sheet.py` | contact sheet (QC: intro / KO / chehre) — `--from/--to/--tail/--every/--file` |
| `scene.py` | scene-change (cut) timestamps |
| `action.py` | loud (action) lamhe + **`--ko`** auto KO window |
| `build_long.py` | full highlight: intro → spaced clips → KO. `--auto-ko` |
| `build.py` | quick highlight (halka build_long) |
| `render.py` | reframe (chehre na katen) + concat + loudnorm + **face-cut QC** |
| `story.py` | Title/Story video — 6 styles (cards + narration + slow-mo replay) |
| `compile.py` | KO compilation / countdown (`--urls` ya `--fighter --n`) |
| `thumbnail.py` | 1280×720 thumbnail — 7 styles |
| `templates.py` | visual look: boost / mirror / zoom / grade / film / speed |
| `commentary.py` | narration timeline → `commentary.json` → voice |
| `broll.py` | b-roll clips add karo |
| `research.py` | fighter record / free-license photos |
| `audio_pro.py` | ElevenLabs (apni key, `config.env`) |
| `persons.py` · `common.py` | shared helpers (face crop, paths) |

---

## 🖼️ Thumbnails — 7 styles

`ko` (knockdown + red glow) · `hero` · `bigword` · `faceoff` (VS, `--left/--right`) ·
`bar` · `arrow` · `sticker`.
Misaalein: `studio/niche/gallery.html` · tafseel: `studio/niche/THUMBNAIL-STYLES.md`.

## 📐 Formats

`16:9` YouTube · `9:16` Shorts/Reels/TikTok · `4:3` · `1:1` · `4:5`.
Kai ek saath comma se: `--format 16:9,9:16`.

## 📺 Niche research (`studio/niche/`)

`COMPETITORS.md` (verified channels + title formulas) · `CHANNEL-DNA.md` (editing style) ·
`THUMBNAIL-STYLES.md` · `gallery.html`.

---

## 📜 Rules (zaroori)

- Sirf **free / original full fights**. Doosron ki edited videos source nahi.
- **Chehre kabhi na katen** — `render.py` auto face-reframe + face-cut QC karta hai.
- Narration mein **jhooti stat / record nahi** — sirf pakka fact ya on-screen graphic.
- Keys (jaise `ELEVENLABS_API_KEY`) sirf `config.env` (gitignored) — kabhi commit / share nahi.
- Downloads & renders (`studio/projects/`, `*.mp4`) commit nahi hote.

## 🍪 YouTube "bot check" (download fail ho to)

YouTube kabhi "Sign in to confirm you're not a bot" maangta hai. Apne browser (jahan YouTube
login hai) ke cookies do:

```bash
python3 studio/tools/fetch.py "<URL>" studio/projects/demo/raw.mp4 --h 720 --cookies-from-browser chrome
```

`chrome` ki jagah `safari` / `firefox` bhi. Mac par Chrome keychain "Allow" maangega — ye normal hai
(cookies sirf tumhare PC par, download ke liye).

## 📁 Aur docs

`START-HERE.md` (3-step quickstart) · `CLAUDE.md` + `studio/CLAUDE.md` (Claude ke liye workflow) ·
`REPLICATE.md` · `studio/niche/`.
