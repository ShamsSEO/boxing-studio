# 🖼️ Thumbnail Styles

`thumbnail.py` ke 5 styles (competitors se seekhe). Har video par style badlo.

| style | look | kab |
|---|---|---|
| `ko` | red glow + bada impact word (bottom) | KO video |
| `hero` | ek fighter bada, doosri taraf 2-line word | profile / power video |
| `bigword` | full frame + ek huge word beech mein | story / "DESTROYED" |
| `faceoff` | do fighters split + VS | fight preview |
| `bar` | neeche red bar + white title | clean / series |

```bash
python3 studio/tools/thumbnail.py --list
python3 studio/tools/thumbnail.py --project <p> --style ko --frame "out/LONG.mp4:88" --text "KNOCKOUT"
python3 studio/tools/thumbnail.py --project <p> --style faceoff --left a.jpg --right b.jpg
```

## Qaide
- Frame `sheet.py` se chuno — chehra saaf + sharp.
- Chehra kabhi na kate (persons.py face crop).
- Record/naam sirf on-screen graphic se (pakka), andaza nahi.
- Zyada dramatic chahiye to dono fighters ke face crops + apna AI tool (prompt khud do).
