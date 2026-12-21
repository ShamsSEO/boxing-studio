# 🥊 START HERE

**Sabse aasan:** is folder ko **Claude Code** mein kholo aur kaho **"setup karo"**, phir
**"<fighter> ka highlight banao — 16:9 aur 9:16"**. Claude baaqi sab khud chalata hai.
Khud chalana ho to neeche 3 step:

```bash
# 1) ye repo lao
git clone https://github.com/ShamsSEO/boxing-studio
cd boxing-studio

# 2) tools check/install
python3 CHECK-MY-PC.py --fix

# 3) menu dekho
python3 studio/tools/menu.py
```

## Pehli video (5 min)
```bash
# fight dhoondo
python3 studio/tools/list.py --fighter "Mike Tyson"

# ek fight ka highlight (16:9 + 9:16)
python3 studio/tools/build_long.py --project tyson-test --url "<YouTube URL>" \
    --format 16:9,9:16 --intro "20-70" --decision "<KO s>-<KO e>"
```
> KO ka waqt `sheet.py` se dekho (andaza nahi):
> `python3 studio/tools/sheet.py tyson-test --tail 400 --every 6`
> Ya KO khud: `build_long.py ... --auto-ko` (crowd roar se dhoondta hai).

## Agar YouTube "bot" check kare
```bash
python3 studio/tools/fetch.py "<URL>" studio/projects/p/raw.mp4 --cookies-from-browser chrome
```

## Aage
- README.md — poora overview + sab tools
- CLAUDE.md / studio/CLAUDE.md — Claude Code ke liye workflow
- studio/niche/ — competitors + editing DNA + thumbnail styles
