# 🥊 Boxing Studio — Build Progress

Apni personal boxing-highlights studio (apna code + apna data, bina kisi license/key ke).

| Phase | Kaam | Status |
|---|---|---|
| Data | Library CSV (fights + fighters) | ✅ 9,911 fights · 16,449 fighter index |
| list.py | Library search | ✅ chal raha |
| CHECK-MY-PC.py | Environment checker | ✅ |
| .gitignore | videos/keys kabhi commit nahi | ✅ |
| fetch.py | YouTube download (yt-dlp + cookie support) | ✅ |
| sheet.py | Contact sheet (QC dekhna) | ✅ |
| build_long.py + render.py | Auto-cut highlight + face reframe + QC | ✅ test render PASS (16:9 + 9:16) |
| README.md + CLAUDE.md | Repo docs | ✅ |
| story.py | Title/Story video (narration + cards + slow-mo) | ✅ test build PASS |
| thumbnail.py | Thumbnail styles (5) | ✅ |
| menu.py | START MENU | ✅ |
| GitHub | Push to ShamsSEO/boxing-studio | ✅ live (public) |

## Note: opencv / face detection
Face-aware reframe + face-cut QC ke liye working opencv chahiye (`opencv-python` 4.x,
Python 3.11/3.12). Agar opencv adhura ho to tool center-crop par gir jaata hai (chalta rehta hai).

## Notes
- Data: `studio/data/fights.csv`, `studio/data/fighters.csv` (user ki apni Google Sheet se export).
- Koi license.py / key / server NAHI — kisi bhi device par clone kar ke chalao.
- Workflow inspired by Boxing Highlights Studio.

## v1.0 structure match (owner parity)
- 20 tools, niche/ + templates/ docs, xlsx data, START-HERE/UPDATES/REPLICATE, studio/CLAUDE.md.
- license.py / config.env NEVER copied (own code + own data).
