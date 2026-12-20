#!/usr/bin/env python3
"""
menu.py — START MENU. Har nayi video se pehle chalao; ye options dikhata hai.
"""
TEXT = r"""
🥊  BOXING STUDIO — START MENU
================================

1) FORMAT  (ek ya kai, comma se):
   16:9  YouTube long   ·   9:16  Shorts/Reels/TikTok   ·   4:3  Instagram
   1:1   FB/IG square    ·   4:5  FB/IG portrait
   (Format ke baghair build nahi hota.)

2) VIDEO TYPE:
   1. Full fight highlight      [beginner]
   2. Quick highlight           [beginner]
   3. Best rounds               [pro]
   4. Fighter ke top KOs        [pro]
   5. Best KOs compilation
   6. Shorts
   7. TITLE / STORY video  ("Top 5 X KOs", "The Night X Destroyed Y")

3) FIGHT:
   list.py se dhoondo, ya apna YouTube link / file do.
     python3 studio/tools/list.py --fighter "Mike Tyson"
     python3 studio/tools/list.py --stats

4) ADD-ONS?  (default NAHI):
   commentary voice · SFX · music · rank badges

--------------------------------
Jaldi shuru (example):
  python3 studio/tools/build_long.py --project tyson-spinks --url "<URL>" \
      --format 16:9,9:16 --intro "20-70" --decision "<KO s>-<KO e>"
"""
if __name__ == "__main__":
    print(TEXT)
