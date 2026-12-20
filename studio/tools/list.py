#!/usr/bin/env python3
"""
list.py — search your own boxing library (studio/data/fights.csv, fighters.csv).

Examples:
  python3 studio/tools/list.py --fighter "Mike Tyson"
  python3 studio/tools/list.py --fighter "Ali" --limit 40
  python3 studio/tools/list.py --channel "Top Rank"
  python3 studio/tools/list.py --year 1974
  python3 studio/tools/list.py --stats
"""
import argparse, csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
FIGHTS = os.path.join(DATA, "fights.csv")
FIGHTERS = os.path.join(DATA, "fighters.csv")

# interview / reaction / non-full-fight noise to hide
NOISE = re.compile(r"\b(react|reaction|interview|press conference|weigh.?in|podcast|"
                   r"breakdown|analysis|preview|face.?off|highlights?|every punch|"
                   r"training|workout|documentary|explained|recap)\b", re.I)


def load(path):
    if not os.path.exists(path):
        sys.exit(f"missing {path} — run the data export first")
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def show(rows, limit):
    for i, r in enumerate(rows[:limit], 1):
        title = (r.get("Title") or "").strip()
        yr = (r.get("Year") or "").strip()
        ch = (r.get("Channel") or "").strip()
        url = (r.get("URL") or "").strip()
        tag = f" [{yr}]" if yr else ""
        print(f"{i:>4}. {title}{tag}")
        print(f"      {ch}  |  {url}")
    more = len(rows) - limit
    if more > 0:
        print(f"\n   … aur {more} aur. --limit barhao.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fighter", help="fighter ka naam (title mein dhoondta hai)")
    ap.add_argument("--channel", help="channel naam")
    ap.add_argument("--year", help="saal, e.g. 1974")
    ap.add_argument("--limit", type=int, default=25)
    ap.add_argument("--all", action="store_true", help="interviews/reactions bhi dikhao")
    ap.add_argument("--stats", action="store_true", help="library ki ginti")
    a = ap.parse_args()

    fights = load(FIGHTS)

    if a.stats:
        yrs = [r["Year"] for r in fights if r.get("Year")]
        chans = {r.get("Channel", "") for r in fights}
        print(f"Fights (full):   {len(fights):,}")
        print(f"Channels:        {len(chans):,}")
        if yrs:
            print(f"Year range:      {min(yrs)}–{max(yrs)}")
        print(f"Fighter index:   {sum(1 for _ in open(FIGHTERS, encoding='utf-8'))-1:,} entries")
        return

    rows = fights
    if a.fighter:
        q = a.fighter.lower()
        rows = [r for r in rows if q in (r.get("Title", "") or "").lower()]
    if a.channel:
        q = a.channel.lower()
        rows = [r for r in rows if q in (r.get("Channel", "") or "").lower()]
    if a.year:
        rows = [r for r in rows if (r.get("Year", "") or "").strip() == str(a.year)]
    if not a.all:
        rows = [r for r in rows if not NOISE.search(r.get("Title", "") or "")]

    if not rows:
        print("Kuch nahi mila. Spelling check karo ya --all lagao.")
        return
    print(f"{len(rows)} fights mile:\n")
    show(rows, a.limit)


if __name__ == "__main__":
    main()
