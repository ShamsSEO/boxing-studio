# 🥊 studio/ — detailed tool reference (Claude ke liye)

Commands TUM chalao. Roman Urdu, chhote jawab. Windows: `python3` → `py`.
Ye student ki apni repo — koi license/key/server nahi.

## Workflow
1. `menu.py` → Format + Type + Fight + Add-ons poocho (EK message).
2. `list.py`/`sources.py` se fight.  3. `fetch.py` download.  4. `sheet.py` se intro/KO nikaalo.
5. `build_long.py`/`build.py`/`story.py`/`compile.py` se banao.  6. `sheet.py` se QC.  7. student ko bhejo.

## Tools
| tool | use |
|---|---|
| `list.py` | `--fighter/--channel/--year/--stats` — library search |
| `sources.py` | `"A vs B"` — YouTube sources (🟢FULL/🔵OFFICIAL/🔴COMP) |
| `fetch.py` | `"<URL>" out.mp4 --h 720 [--cookies-from-browser chrome]` |
| `sheet.py` | contact sheet: `--from/--to/--tail/--every/--file/--video` |
| `scene.py` / `action.py` | scene cuts / loud (action) moments — andaze ke liye. `action.py <v> --ko` = auto KO window (crowd roar) `KO_RANGE: s-e` |
| `build_long.py` | full highlight: `--intro a-b --decision a-b --structure best-parts/crop-skip/hook --format ...` · `--auto-ko` = KO khud dhoondo (decision na do to) |
| `build.py` | quick highlight (halka build_long) |
| `render.py` | `<p> --plan plan.json` — reframe + concat + loudnorm + face-cut QC |
| `templates.py` | visual look: boost/mirror/zoom/grade/film/speed |
| `story.py` | `<p> new/build` — Top-5 / story (cards + narration + slow-mo) |
| `compile.py` | `--urls "U@s-e,..."` ya `--fighter --n` — KO compilation/countdown |
| `thumbnail.py` | `--style ko/hero/bigword/faceoff/bar --frame <name>:<sec>` |
| `commentary.py` | `<p> timeline` → `commentary.json` → `<p> make [--engine elevenlabs]` |
| `broll.py` | `<p> add --self s-e --after N` / `--url ...` |
| `research.py` | `page/record "<fighter>"` · `photos "<fighter>" --project <p>` (free-license) |
| `audio_pro.py` | ElevenLabs (student ki apni key, config.env) |
| `persons.py`/`common.py` | shared helpers (face crop, paths) |

## HARD rules
- Default = sirf asli fight. Music/SFX/commentary/broll SIRF jab student maange.
- Intro se shuru, KO/decision end par lazmi. Clips ~3s (Shorts 2.5s). 10-15s lagataar same footage nahi.
- **Chehre kabhi na katen** — render face-reframe + QC. `❌ QC FAIL` → clip waqt badlo ya `"no_reframe": true`.
- Asli audio -16 LUFS. Narration mein jhooti stat/record nahi (sirf pakka source/on-screen).
- Footage sirf free/original full fights. Keys sirf config.env.
