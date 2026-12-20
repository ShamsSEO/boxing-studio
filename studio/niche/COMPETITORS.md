# 📺 Competitor channels — faceless boxing highlights

Ye public YouTube channels hain is niche ke. **Sirf ideas** (title / thumbnail / format) lo —
unki video kabhi source mat banao (unki edit/logo/branding = copyright strike). Source hamesha asli
full fight (`list.py`). Live data verify: `python3 studio/tools/sources.py "<fighter> knockouts"`.

## A) Faceless creators (yahi format tum banate ho)

| Channel | Scale | Kya banate hain |
|---|---|---|
| **VoteSport** | ~1.3M | Ek fighter ke KOs ki kahani ("KO Demon!", "Inhuman Power!") — `compile.py --fighter` / `story.py --style story` |
| **Boxing Extra** | ~650K | "Top 25 BRUTAL KOs", lambi compilations — countdown |
| **Timeless Boxing** | ~230K | `A (Country) vs B (Country) \| Full Fight Highlights` — face-off + flags + record thumbnail |
| **Ali Way Boxing** | mid | `A vs B \| KNOCKOUT, Boxing Fight Highlights HD` |
| **The Boxing Round Up** | mid | "60 Minutes Of Undefeated Boxers Getting Knocked Out" |
| **Die Hard Fighting** | mid | "X vs Y Was ELITE 😎", body-shot compilations |
| **Boxing Zone** | mid | "The Fastest Knockouts In X's Career" — arrow + number thumbnail |
| **V Top 10** | mid | "10 X Greatest Knockouts" — sticker thumbnail |
| **BLTV Extra** | large | documentary-style "Quick Hits" / "Greatest Hits" — `story.py --style life/greatest-hits` |
| **Mad About Sports** | mid | 9:16 #shorts legend fights |

## B) Official / source channels (benchmark — yahan se copyright claim sab se zyada)
DAZN Boxing · Top Rank Boxing · Matchroom Boxing · Premier Boxing Champions · Ring Magazine.
> Nayi fights (Canelo, Usyk, Fury) in par hain — strike khatra zyada. Purani/free full fights se shuru karo.

## Title formulas jo chal rahe hain
- `Fighter A (Country) vs Fighter B (Country) | Full Fight Highlights`
- `A vs B | KNOCKOUT, Boxing Fight Highlights HD`
- `60 Minutes Of <X> Knockouts` / `Top 25 BRUTAL <X> KOs`
- `<Hype 2-3 lafz>! <short story> - <Fighter>` (VoteSport)
- `The Fastest Knockouts In <Fighter>'s Career`
- `<A> vs <B> Was ELITE 😎`

> Apni research se barhao — `sources.py` aur YouTube search se naye channels + live views add karo.
