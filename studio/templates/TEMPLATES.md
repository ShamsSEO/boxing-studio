# 🎨 Visual Templates (looks)

`templates.py` se apply hote hain. Har video par alag look = copyright-safe + fresh.

| template | kya karta hai | kab |
|---|---|---|
| `boost` | halki saturation + contrast | default, saaf |
| `mirror` | horizontal flip | copyright-safe (logo/edit alag lagti hai) |
| `zoom` | 105% punch-in | tight, energetic |
| `grade` | teal/orange cinematic | modern highlight |
| `film` | warm grade + halka grain + vignette | old/legend fights, story |
| `speed` | 1.08x | thori tez pacing |
| `reframe` | kuch nahi (render ka face-reframe) | jab footage already tight ho |

```bash
python3 studio/tools/templates.py --in in.mp4 --out out.mp4 --template film
python3 studio/tools/templates.py --list
```
Note: chehre kabhi na katen — `zoom` ke baad `sheet.py` se check karo.
