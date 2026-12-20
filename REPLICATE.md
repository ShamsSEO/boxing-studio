# 🔁 REPLICATE — doosre sport ki apni studio

Ye repo boxing ke liye hai. Isi tarah **apni alag repo** kisi aur combat sport (MMA/UFC,
kickboxing, Muay Thai, slap) ke liye ban sakti hai — **apna code, apna data, koi license/key nahi.**

## Nakhsha
1. **Data** — us sport ki full-fight library banao (`studio/data/*.csv`):
   columns: Channel, Title, Year, Duration, URL, Source. Sirf free/original full uploads.
2. **Tools** — isi repo ke `studio/tools/*.py` ka structure (reframe + QC + plan + story).
   Detection us sport ke hisaab se badlo (MMA: submission/tap-out, head-kick; slap: KO).
3. **Formats** — 16:9 / 9:16 / 4:3 / 1:1 / 4:5 (render.py FORMATS).
4. **Niche** — `studio/niche/` mein us sport ke faceless competitors + thumbnail styles +
   editing DNA (khud research — andaza nahi).
5. **GitHub** — public repo `<sport>-highlights-studio`, `.gitignore` mein projects/ + *.mp4 + config.env.

## Kabhi nahi
- `license.py` / key system / kisi aur ka server copy nahi.
- API key / token / config.env commit nahi.
- Doosre channel ki edited video source nahi — sirf original full fights.

## Workflow credit
Workflow inspired by *Boxing Highlights Studio*. Ye repo uska **apna, independent** re-build hai.
