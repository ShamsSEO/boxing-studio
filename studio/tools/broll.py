#!/usr/bin/env python3
"""
broll.py — commentary ke saath chhoti b-roll (walkout/crowd/press) daalo (kul 10% se kam).

  python3 studio/tools/broll.py <p> list
  python3 studio/tools/broll.py <p> add --self 120-125 --after 3     # isi fight ka lamha
  python3 studio/tools/broll.py <p> add --url "<press conf URL>" --s 30 --e 35 --after 12

b-roll entries studio/projects/<p>/broll.json mein jama hoti hain; render se pehle apply hoti hain.
"""
import argparse, json, os, sys
from common import pdir, run

HERE = os.path.dirname(os.path.abspath(__file__))


def load(d):
    p = os.path.join(d, "broll.json")
    return json.load(open(p)) if os.path.exists(p) else []


def save(d, data):
    json.dump(data, open(os.path.join(d, "broll.json"), "w"), indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("action", choices=["list", "add", "clear"])
    ap.add_argument("--self", dest="selfr", help="isi fight ka range s-e")
    ap.add_argument("--url"); ap.add_argument("--s", type=float); ap.add_argument("--e", type=float)
    ap.add_argument("--after", type=float, default=0, help="output ke kis second ke baad daalo")
    a = ap.parse_args()
    d = pdir(a.project)
    data = load(d)
    if a.action == "list":
        if not data:
            print("koi b-roll nahi.")
        for i, b in enumerate(data):
            print(f"  {i}. after {b['after']}s  <- {b.get('src','self')} {b.get('s')}-{b.get('e')}")
        return
    if a.action == "clear":
        save(d, []); print("saaf."); return
    # add
    if a.selfr:
        s, e = a.selfr.split("-")
        data.append({"src": "self", "s": float(s), "e": float(e), "after": a.after})
    elif a.url:
        bdir = os.path.join(d, "broll"); os.makedirs(bdir, exist_ok=True)
        f = os.path.join(bdir, f"b{len(data)}.mp4")
        if not os.path.exists(f):
            run([sys.executable, os.path.join(HERE, "fetch.py"), a.url, f])
        data.append({"src": os.path.relpath(f, d), "s": a.s or 0, "e": a.e or 5, "after": a.after})
    else:
        sys.exit("--self s-e ya --url do")
    save(d, data)
    print(f"✓ add. total {len(data)}. render se pehle apply hogi.")


if __name__ == "__main__":
    main()
