# 🧬 Editing DNA — top boxing videos kaise edit hote hain

Top competitor videos ko dekh/sun kar nikaali gayi "recipe". Isi style par apni video banao.
(Analyze karne ka tareeqa: `sheet.py` se har 2s frames + audio suno.)

## Sab mein common (HAR story/compilation video)
1. **Hook (0–10s):** seedha sab se zabardast lamha — KO teaser / 3 KO lagataar / legend ka asli quote.
   **Slow photo ya black title se shuru = kamzor.**
2. **Clip length:** 1–3s cuts (montage). Context/kahani par 4–6s. 10s+ lagataar same footage kabhi nahi.
3. **KO presentation:** narration KO se pehle **ruk** jaati hai → asli commentary + crowd roar → KO real-time →
   **slow-mo replay + freeze** + bass impact → narrator ek line.
4. **Text kam se kam:** black-screen title cards nahi. Naam/record = broadcast graphic ya footage ke upar kone mein (3s, fade).
5. **Narration:** deep documentary tone, continuous storytelling (play-by-play nahi). Asli fight audio bhi chalta hai.
6. **Music:** cinematic / dark hip-hop beat — **narration/transitions par** aata hai, **live fight exchanges par** hat jaata hai
   (warna "fight ke upar irrelevant music" lagta hai). KO par music dip, raw crowd haavi.
7. **Color:** archival grain / halki desaturation; chehre par aahista zoom.
8. **Outro:** legacy line + seedha sawal ("X vs Y — who wins?") + like/subscribe.

## Reference analysis (is repo ke liye kiya gaya)
| Video | Length | Median shot | Narration | Music | Tool style |
|---|---|---|---|---|---|
| [BLTV "Quick Hits" — Mike Tyson](https://www.youtube.com/watch?v=kFpYU43QU4c) | ~11 min | ~2.6s | heavy (~75%) | dark cinematic hip-hop/trap, continuous, duck under VO | `life` / `story` |

**BLTV Quick Hits DNA:** interview-clip + action hook → "QUICK HITS" sting → chronological story with red/white
section cards over footage → slow-mo on KOs → deep VO throughout + real commentary soundbites → VHS/B&W dramatic grade.

## Styles → `story.py --style`
| style | kis jaisा | kab |
|---|---|---|
| `countdown` | Boxing Extra / V Top 10 | "Top 5/10 X Knockouts" — #N cards |
| `night` | — | "The Night X Destroyed Y" — ek fight, round cards |
| `story` | VoteSport | "KO Demon! X" — hook + lower-thirds |
| `life` | BLTV / Boxing&MMA | "X: Full Story" — bachpan se aaj, B&W photo chapters |
| `greatest-hits` | BLTV Extra | har fight ek chapter + asli commentary soundbites |
| `fast` | BLTV speed | tez compilation, narration nahi, 1.5s cuts, SFX |

> Apni research se barhao — aur videos analyze karke yahan add karo.
